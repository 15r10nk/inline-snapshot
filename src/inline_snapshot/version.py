is_insider = False

insider_version = ""

__version__ = "0.38.0"

if is_insider:
    __version__ += "." + insider_version
