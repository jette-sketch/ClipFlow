import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from clipflow_core import authorize_update, signed_update

class StrictAuthTests(unittest.TestCase):
    def setUp(self):
        self.secret = 'synthetic-test-secret'
        self.chat, self.sender = -100123, 42
        self.payload = dict(update_id=1, chat_id=self.chat, sender_id=self.sender,
                            text='/status', signature=signed_update(self.secret, 1, self.chat, self.sender, '/status'))
    def check(self, **changes):
        return authorize_update(self.secret, self.chat, self.sender, dict(self.payload, **changes))
    def test_valid_integer_ids(self): self.assertTrue(self.check())
    def test_bool_update_id(self): self.assertFalse(self.check(update_id=True))
    def test_fractional_update_id(self): self.assertFalse(self.check(update_id=1.9))
    def test_integral_float_update_id(self): self.assertFalse(self.check(update_id=1.0))
    def test_string_update_id(self): self.assertFalse(self.check(update_id='1'))
    def test_fractional_sender_id(self): self.assertFalse(self.check(sender_id=42.9))
    def test_fractional_chat_id(self): self.assertFalse(self.check(chat_id=-100123.9))
    def test_string_sender_id(self): self.assertFalse(self.check(sender_id='42'))
    def test_string_chat_id(self): self.assertFalse(self.check(chat_id='-100123'))
    def test_wrong_chat(self): self.assertFalse(self.check(chat_id=-100124))
    def test_wrong_sender(self): self.assertFalse(self.check(sender_id=43))
    def test_mutated_text(self): self.assertFalse(self.check(text='/clip'))
    def test_wrong_signature(self): self.assertFalse(self.check(signature='0'*64))
    def test_negative_id(self): self.assertFalse(self.check(update_id=-1))
    def test_missing_id(self):
        del self.payload['update_id']
        self.assertFalse(self.check())
    def test_nonascii_signature(self): self.assertFalse(self.check(signature='é'))
    def test_nontext_message(self): self.assertFalse(self.check(text=1))
    def test_overflow_id(self): self.assertFalse(self.check(update_id=float('inf')))

if __name__ == '__main__': unittest.main()
