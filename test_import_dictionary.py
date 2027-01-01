import importlib.util, tempfile, unittest, json
from pathlib import Path
p=Path(__file__).parents[1]/'tools'/'import_dictionary.py'
spec=importlib.util.spec_from_file_location('wdimport',p); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

class ImporterTests(unittest.TestCase):
 def test_unknown_cefr_is_not_eligible(self):
  x=mod.parse_row({'word':'sample','translation':'пример','pos':'noun','definition':'A test item','example':'This is a sample sentence.','example_ru':'Это пример предложения.','source':'Test source'},1)
  self.assertIsNone(x['card']['level']); self.assertIn('cefr_unknown',x['flags'])
 def test_pos_mapping(self): self.assertEqual(mod.parse_row({'word':'run','translation':'бежать','pos':'verb'},1)['card']['pos'],'гл.')
 def test_unknown_pos_is_flagged(self):
  x=mod.parse_row({'word':'sample','translation':'пример','pos':'mystery'},1)
  self.assertFalse(x['pos_valid']); self.assertIn('unknown_pos_label',x['flags'])
 def test_existing_app_pos_labels_are_valid(self):
  for label in mod.VALID_POS: self.assertTrue(mod.parse_row({'word':'sample','translation':'пример','pos':label},1)['pos_valid'],label)
 def test_normalization(self): self.assertEqual(mod.norm('  Don’t   worry '),"don't worry")
 def test_rejects_bad_headword(self): self.assertFalse(mod.WORD_RE.fullmatch('New York 2024'))
 def test_accepts_hyphenated_headword(self): self.assertTrue(mod.WORD_RE.fullmatch('well-known'))
 def test_accepts_contraction(self): self.assertTrue(mod.WORD_RE.fullmatch("don't"))
 def test_invalid_frequency_is_not_scored(self):
  x=mod.parse_row({'word':'sample','translation':'пример','pos':'noun','frequency':'often'},1)
  self.assertIn('invalid_frequency',x['flags'])
 def test_missing_source_is_flagged(self):
  x=mod.parse_row({'word':'sample','translation':'пример','pos':'noun'},1)
  self.assertIn('missing_source',x['flags'])

if __name__=='__main__': unittest.main()
