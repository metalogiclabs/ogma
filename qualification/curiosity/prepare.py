"""Use HTTPS Hackage delivery, keeping Cabal's signed-index checks enabled."""
from pathlib import Path
import sys

source = Path('Dockerfile').read_text()
assert source.count('RUN cabal update\n') == 1
source = source.replace('RUN cabal update\n', '''RUN cabal user-config init && \\
    sed -i -E 's|^([ ]*)url: https?://hackage.haskell.org/?$|  url: https://hackage-content.haskell.org/|; s/^[ ]*-- secure: True/  secure: True/' /root/.config/cabal/config && \\
    grep 'url: https://hackage-content.haskell.org/' /root/.config/cabal/config && \\
    grep '^  secure: True' /root/.config/cabal/config && \\
    (cabal update || cabal update)
''')
# Reuse already downloaded packages on a transient mirror failure.
for cmd in ('cabal install --lib', 'cabal install ogma-cli:ogma'):
    start = source.index(cmd)
    end = source.index('\nRUN ' if cmd.endswith('lib') else '\n\nCOPY', start)
    original = source[start:end]
    source = source[:start] + '(' + original + ' || ' + original + ')' + source[end:]
Path(sys.argv[1]).write_text(source)
