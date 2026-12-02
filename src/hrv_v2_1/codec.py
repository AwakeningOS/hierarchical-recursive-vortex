"""Oracle-free self-contained AST + lineage bitstream codec with CRC-16-CCITT (CRITICAL-02 fix)."""
from . import dsl

TOKEN_BITS = 5
LINE_LEN_BITS = 4
NODE_ID_BITS = 6
CRC_BITS = 16
CRC_POLY = 0x1021
CRC_INIT = 0xFFFF

OPEN_NODE = 18
CLOSE_NODE = 19
END_OF_STREAM = 20

MAX_LINE_LEN = (1 << LINE_LEN_BITS) - 1   # 15
MAX_NODE_ID = (1 << NODE_ID_BITS) - 1     # 63
MAX_DEPTH = 16

_OP_TO_CODE = {op: idx for idx, op in enumerate(dsl.OPS)}


def crc16_ccitt_bits(payload_bits: int, payload_width: int) -> int:
    """Compute deterministic 16-bit CRC-16-CCITT (poly=0x1021, init=0xFFFF) over MSB-first payload bits."""
    crc = CRC_INIT
    for shift in range(payload_width - 1, -1, -1):
        bit = (payload_bits >> shift) & 1
        msb = (crc >> 15) & 1
        crc = (crc << 1) & 0xFFFF
        if msb ^ bit:
            crc ^= CRC_POLY
    return crc


class _BitWriter:
    __slots__ = ("bits", "width")

    def __init__(self):
        self.bits = 0
        self.width = 0

    def write(self, value: int, nbits: int):
        if value < 0 or value >= (1 << nbits):
            raise ValueError(f"value {value} out of range for {nbits}-bit field")
        self.bits = (self.bits << nbits) | value
        self.width += nbits


class _BitReader:
    __slots__ = ("bits", "width", "pos")

    def __init__(self, bits: int, width: int):
        self.bits = bits
        self.width = width
        self.pos = 0

    @property
    def remaining(self) -> int:
        return self.width - self.pos

    def read(self, nbits: int):
        if self.pos + nbits > self.width:
            return None
        shift = self.width - self.pos - nbits
        val = (self.bits >> shift) & ((1 << nbits) - 1)
        self.pos += nbits
        return val


def serialize_macro(tree: dict) -> tuple[int, int]:
    """Encode a full nested macro AST and all lineage tags into a canonical bitstream with CRC-16-CCITT."""
    if not isinstance(tree, dict) or "line" not in tree or "parts" not in tree:
        raise ValueError("macro root must be a dict with 'line' and 'parts'")
    flat = dsl.leaves(tree)
    if not (2 <= len(flat) <= 18):
        raise ValueError(f"macro leaf count {len(flat)} outside [2, 18]")

    writer = _BitWriter()

    def emit_node(node, depth):
        if depth > MAX_DEPTH:
            raise ValueError("AST nesting exceeds maximum depth")
        if isinstance(node, str):
            code = _OP_TO_CODE.get(node)
            if code is None:
                raise ValueError(f"unknown operator: {node!r}")
            writer.write(code, TOKEN_BITS)
            return
        if not isinstance(node, dict) or "line" not in node or "parts" not in node:
            raise ValueError("invalid AST node")
        line = node["line"]
        parts = node["parts"]
        if not line or len(line) > MAX_LINE_LEN:
            raise ValueError(f"invalid lineage length: {len(line)}")
        if not parts:
            raise ValueError("empty parts list in AST node")
        writer.write(OPEN_NODE, TOKEN_BITS)
        writer.write(len(line), LINE_LEN_BITS)
        for nid in line:
            if not isinstance(nid, int) or isinstance(nid, bool) or not (0 <= nid <= MAX_NODE_ID):
                raise ValueError(f"node id {nid!r} outside [0, {MAX_NODE_ID}]")
            writer.write(nid, NODE_ID_BITS)
        for part in parts:
            emit_node(part, depth + 1)
        writer.write(CLOSE_NODE, TOKEN_BITS)

    emit_node(tree, 0)
    crc = crc16_ccitt_bits(writer.bits, writer.width)
    tx_bits = (writer.bits << CRC_BITS) | crc
    return tx_bits, writer.width + CRC_BITS


def deserialize_macro(received_bits: int, width: int) -> dict | None:
    """Oracle-free receiver decoder: reconstructs AST + lineage strictly from (received_bits, width)."""
    if not isinstance(received_bits, int) or not isinstance(width, int):
        return None
    if width <= CRC_BITS or received_bits < 0 or received_bits >= (1 << width):
        return None

    payload_width = width - CRC_BITS
    payload_bits = received_bits >> CRC_BITS
    rx_crc = received_bits & 0xFFFF
    if crc16_ccitt_bits(payload_bits, payload_width) != rx_crc:
        return None

    reader = _BitReader(payload_bits, payload_width)

    def parse_node(depth: int):
        if depth > MAX_DEPTH:
            return None
        k = reader.read(LINE_LEN_BITS)
        if k is None or k < 1:
            return None
        line = []
        for _ in range(k):
            nid = reader.read(NODE_ID_BITS)
            if nid is None:
                return None
            line.append(nid)
        parts = []
        while True:
            tok = reader.read(TOKEN_BITS)
            if tok is None:
                return None
            if 0 <= tok < len(dsl.OPS):
                parts.append(dsl.OPS[tok])
            elif tok == OPEN_NODE:
                child = parse_node(depth + 1)
                if child is None:
                    return None
                parts.append(child)
            elif tok == CLOSE_NODE:
                if not parts:
                    return None
                return {"line": line, "parts": parts}
            else:
                return None

    first_tok = reader.read(TOKEN_BITS)
    if first_tok != OPEN_NODE:
        return None
    tree = parse_node(0)
    if tree is None or reader.remaining != 0:
        return None

    flat = dsl.leaves(tree)
    if not (2 <= len(flat) <= 18):
        return None
    return tree
