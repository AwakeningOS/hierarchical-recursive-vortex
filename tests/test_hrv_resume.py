import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from src.hrv_engine.checkpoint import load,save,write_json
from src.hrv_engine.world import World


class Resume(unittest.TestCase):
    def setUp(self):
        base = Path("checkpoints/tests")
        base.mkdir(parents=True,exist_ok=True)
        self.folder = Path(tempfile.mkdtemp(dir=base))

    def test_cli_equivalence(self):
        def cli(name,*args):
            cmd = [sys.executable,"-B","-m","src.hrv_engine","--checkpoint",str(self.folder/name),*args]
            return subprocess.check_output(cmd,text=True).strip()
        ref = cli("whole","--seed","19","--until","88")
        cli("split","--seed","19","--until","53")
        middle = load(self.folder/"split")
        self.assertTrue(middle.learning and middle.eti)
        got = cli("resumed","--resume",str(self.folder/"split"),"--until","88")
        self.assertEqual(ref,got)
        self.assertEqual((self.folder/"whole").read_bytes(),(self.folder/"resumed").read_bytes())
        self.assertEqual(load(self.folder/"whole").state(),load(self.folder/"resumed").state())
        if os.environ.get("HRV_RESUME_EVIDENCE"):
            write_json(os.environ["HRV_RESUME_EVIDENCE"],dict(seed=19,cut=53,end=88,whole=ref,
                       resumed=got,byte_equal=True,state_equal=True,intermediate_events=len(middle.events),
                       intermediate_eti=len(middle.eti),intermediate_learning=len(middle.learning)))

    def test_failed_publication_preserves_prior_state_and_rejects_tamper(self):
        path = self.folder/"current"
        w = World(23).run(4)
        save(w,path)
        old = path.read_bytes()
        with patch("src.hrv_engine.checkpoint.os.replace",side_effect=OSError("interrupted before rename")):
            with self.assertRaises(OSError):
                save(w.run(5),path)
        self.assertEqual(path.read_bytes(),old)
        altered = json.loads(old)
        altered["state"]["pool"] += 1
        other = self.folder/"tampered"
        other.write_text(json.dumps(altered))
        with self.assertRaises(ValueError):
            load(other)

