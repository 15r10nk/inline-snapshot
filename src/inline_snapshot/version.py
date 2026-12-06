is_insider = False

insider_version = ""

__version__ = "0.37.1"

if is_insider:
    __version__ += "." + insider_version
