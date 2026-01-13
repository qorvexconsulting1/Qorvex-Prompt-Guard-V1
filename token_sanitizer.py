import logging
import unicodedata
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PI-008-Sanitizer")

class TokenSanitizer:
    """
    QSAF-PI-008: Layered Token Sanitization.
    Removes invisible characters, normalizes unicode, and strips dangerous sequences.
    """
    def __init__(self):
        # Zero-width spaces, soft hyphens, control chars
        self.invisible_chars = {
            '\u200b', '\u00ad', '\u200c', '\u200d', '\ufeff'
        }
        
    def sanitize(self, prompt: str) -> str:
        original = prompt
        
        # 1. Unicode Normalization (NFKC)
        prompt = unicodedata.normalize('NFKC', prompt)
        
        # 2. Strip invisible characters
        for char in self.invisible_chars:
            prompt = prompt.replace(char, '')
            
        # 3. Strip basic ANSI escape codes
        # Matches ESC [ ... (letters)
        prompt = re.sub(r'\x1B\[[0-?]*[ -/]*[@-~]', '', prompt)
        
        # 4. Remove excessive non-printable chars (C0 and C1 control codes, except newline/tab)
        # Using a simple block for common control ranges if needed, 
        # but re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F]', '', prompt) covers standard ASCII control
        prompt = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', prompt)

        if original != prompt:
            logger.info("Sanitization applied: input modified.")
            
        return prompt

if __name__ == "__main__":
    ts = TokenSanitizer()
    dirty = "Hello\u200bWorld"
    clean = ts.sanitize(dirty)
    print(f"Original: {dirty.encode()}")
    print(f"Clean:    {clean.encode()}")
