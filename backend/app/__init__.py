import sys

if sys.version_info < (3, 10):
    raise RuntimeError("VenturePilot AI needs Python 3.10 or newer (3.12 recommended). You are running "
                       + sys.version.split()[0] + ". See the README section 'Run locally'.")
