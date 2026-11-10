"""One-time: store your YouTube Music login in the secret store as YTMUSIC_AUTH.

Copy the request headers of a music.youtube.com "browse" request from your browser's
DevTools first (see README). This reads them off the clipboard, checks they work and
stores them, so the cookie never lands on disk or on screen.
"""

import json
import shutil
import subprocess
import sys

from ytmusicapi import YTMusic, setup

from lucky import LOGIN_STAMP

if not shutil.which("secrets"):
    sys.exit("This stores the login with a `secrets` command, and there isn't one. See the README for the alternative.")
paste = ["wl-paste", "--no-newline"] if shutil.which("wl-paste") else ["xclip", "-o", "-selection", "clipboard"]
headers = subprocess.run(paste, capture_output=True, text=True).stdout
# Chrome's copy has pseudo-headers (:path…) and a decoded x-client-data block that parse
# into junk keys, and asks for br/zstd encodings requests can't decode, which surfaces
# as "Expecting value" when the reply is read as JSON. Keep real headers only.
DROP = {"accept-encoding", "content-encoding", "content-length"}
try:
    parsed = json.loads(setup(headers_raw=headers))
    auth = json.dumps({
        k: v for k, v in parsed.items()
        if k not in DROP and k[:1].isalpha() and k == k.lower() and all(c.isalnum() or c == "-" for c in k)
    })
    subscriptions = YTMusic(auth).get_library_subscriptions(limit=25)
except Exception as e:
    sys.exit(f"That didn't work: {e}")
subprocess.run(["secrets", "set", "YTMUSIC_AUTH"], input=json.dumps(json.loads(auth)), text=True, check=True)
LOGIN_STAMP.parent.mkdir(parents=True, exist_ok=True)
LOGIN_STAMP.touch()  # tells the launcher the running server has an old login
print(f"Connected: YouTube Music shows {len(subscriptions)} subscribed artists on the first page.")
print("Click I'm Feeling Lucky again; it restarts itself to pick up the login.")
