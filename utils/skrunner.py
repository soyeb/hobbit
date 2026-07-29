import art
import sys
import os

HOBBIT_HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOBBIT_SKOOL = '{}/sources/hobbit.skool'.format(HOBBIT_HOME)

SKOOLKIT_HOME = os.environ.get('SKOOLKIT_HOME')
SKOOLKIT_TOOLS = "{}/tools".format(SKOOLKIT_HOME)
if SKOOLKIT_HOME:
    if not os.path.isdir(SKOOLKIT_HOME):
        sys.stderr.write('SKOOLKIT_HOME={}: directory not found\n'.format(SKOOLKIT_HOME))
        sys.exit(1)
    sys.path.insert(0, SKOOLKIT_HOME)
    from skoolkit import skool2asm, skool2html
else:
    try:
        from skoolkit import skool2asm, skool2html
    except ImportError:
        sys.stderr.write('Error: SKOOLKIT_HOME is not set, and SkoolKit is not installed\n')
        sys.exit(1)

sys.stderr.write("Found SkoolKit in {}\n".format(skool2html.PACKAGE_DIR))

# Monkey-patch AsmWriter for hobbit-specific macros
from skoolkit.skoolasm import AsmWriter
from skoolkit import skoolmacro
from skoolkit.skoolmacro import parse_ints, parse_strings

def _expand_firstletter(self, text, index):
    end, address = parse_ints(text, index, 1)
    base = self.snapshot[int(address) & 0xFFFF]
    extra = self.snapshot[(int(address) + 1) & 0xFFFF]
    ch = chr(0x40 + (base & 0x1F))
    suffix = ''
    if extra & 0x40:
        suffix = ' (PREPOSITION)'
    elif extra & 0x20:
        suffix = ' (SYSTEM_PRONOUN)'
    if base & 0x40:
        suffix = ' (ARTICLE_MISC)'
    if base & 0x80:
        suffix = ' (DUNNO)'
    return end, ch + suffix

def _expand_letter(self, text, index):
    end, address = parse_ints(text, index, 1)
    b = self.snapshot[int(address) & 0xFFFF]
    ch = chr(0x40 + (b & 0x1F))
    suffix = ''
    if b & 0x80:
        suffix = ' +$80 (escape)'
    elif b & 0x40:
        suffix = ' (PREPOSITION?)'
    elif b & 0x20:
        suffix = ' (SYSTEM_PRONOUN?)'
    return end, ch + suffix

AsmWriter.expand_firstletter = _expand_firstletter
AsmWriter.expand_letter = _expand_letter

# Catch unknown macros (HTML formatting) gracefully
_orig_expand = AsmWriter.expand
def _patched_expand(self, text):
    try:
        return _orig_expand(self, text)
    except skoolmacro.SkoolParsingError:
        import re
        cleaned = re.sub(r'#[A-Z0-9_]+(\([^)]*\)|"[^"]*")?\s*', '', text).strip()
        return cleaned
AsmWriter.expand = _patched_expand

def run_skool2asm():
    skool2asm.main(sys.argv[1:] + [HOBBIT_SKOOL])

def run_skool2html():
    options = "-c Config/InitModule={}:publish -d {}/build/html".format(SKOOLKIT_TOOLS, HOBBIT_HOME)
    art.tprint("The Hobbit")
    hex = '-H -c Config/GameDir=hobbit --var pub=2'
    dec = '-D -c Config/GameDir=hobbit/dec --var pub=4'
    skool2html.main(options.split() + hex.split() + sys.argv[1:] + [HOBBIT_SKOOL])
    skool2html.main(options.split() + dec.split() + sys.argv[1:] + [HOBBIT_SKOOL])
