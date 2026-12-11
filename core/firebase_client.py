import logging
import requests
import json
import time

logger = logging.getLogger(__name__)

FIREBASE_API_KEY = "AIzaSyDHKGjbIMXam31tguYnm0ppJZ9fL7YDWBM"

class FirebaseClient:
    def __init__(self, db_url=None, passcode=None, api_key=None, app_check_token=None):
        """
        db_url: Firebase Realtime Database URL, e.g. "https://my-project-default-rtdb.firebaseio.com"
        passcode: The guild password, used as a secure namespace path.
        api_key: Optional Firebase Web API Key for Anonymous Auth.
        app_check_token: Optional Firebase App Check token for abuse protection.
        """
        self._db_url = None
        self.db_url = db_url
        self.passcode = passcode if passcode else "default"
        self.api_key = api_key.strip() if (api_key and isinstance(api_key, str) and api_key.strip()) else FIREBASE_API_KEY
        self.app_check_token = app_check_token

        # Anonymous Auth token state
        self._id_token = None
        self._refresh_token_str = None
        self._token_expiry = 0
        
        # Persistent HTTP session for connection pooling and keep-alive
        self.session = requests.Session()
        adapter = requests.adapters.HTTPAdapter(pool_connections=5, pool_maxsize=10, max_retries=2)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        self.set_app_check_token(app_check_token)

    def close(self):
        """Close the underlying HTTP session."""
        try:
            self.session.close()
        except Exception:
            pass

    def sign_in_anonymously(self):
        """Sign in anonymously via Firebase Auth REST API. Returns True on success."""
        if not self.api_key:
            logger.warning("Firebase API Key 未設定，無法執行匿名登入。")
            return False
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={self.api_key}"
        try:
            resp = self.session.post(url, json={"returnSecureToken": True}, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                self._id_token = data.get("idToken")
                self._refresh_token_str = data.get("refreshToken")
                expires_in = int(data.get("expiresIn", 3600))
                self._token_expiry = time.time() + expires_in
                uid = data.get("localId", "unknown")
                logger.info(f"Firebase 匿名登入成功, uid: {uid}")
                return True
            else:
                logger.warning(f"Firebase 匿名登入失敗 (HTTP {resp.status_code}): {resp.text}。若 Database 規則為 auth != null，請在 [設定] 中輸入有效的 Firebase Web API Key 並確保 Firebase Console 中已開啟匿名登入 (Anonymous)。")
                return False
        except Exception as e:
            logger.error(f"Firebase 匿名登入例外: {e}")
            return False

    def _refresh_id_token(self):
        """Refresh the id token using the refresh token. Returns True on success."""
        if not self._refresh_token_str or not self.api_key:
            return False
        url = f"https://securetoken.googleapis.com/v1/token?key={self.api_key}"
        try:
            resp = self.session.post(url, json={
                "grant_type": "refresh_token",
                "refresh_token": self._refresh_token_str
            }, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                self._id_token = data.get("id_token")
                self._refresh_token_str = data.get("refresh_token", self._refresh_token_str)
                expires_in = int(data.get("expires_in", 3600))
                self._token_expiry = time.time() + expires_in
                logger.info("Firebase Auth token 刷新成功")
                return True
            else:
                logger.error(f"Firebase token 刷新失敗: HTTP {resp.status_code}")
                return False
        except Exception as e:
            logger.error(f"Firebase token 刷新例外: {e}")
            return False

    def _get_valid_token(self):
        """Get a valid id token, refreshing or re-signing-in as needed."""
        if self._id_token and time.time() < (self._token_expiry - 300):
            return self._id_token
        # Token expired or about to expire
        if self._refresh_token_str:
            if self._refresh_id_token():
                return self._id_token
        # No refresh token or refresh failed, sign in again
        if self.sign_in_anonymously():
            return self._id_token
        return None

    def set_app_check_token(self, token):
        """Dynamically update App Check token for HTTP requests (only if it is a valid signed JWT App Check token)."""
        self.app_check_token = token
        token_str = str(token).strip() if token else ""
        # Only send X-Firebase-AppCheck header if token is a signed JWT (has 3 parts separated by dots), not a reCAPTCHA site key
        if token_str and token_str.count(".") == 2:
            self.session.headers.update({"X-Firebase-AppCheck": token_str})
        else:
            self.session.headers.pop("X-Firebase-AppCheck", None)

    @property
    def db_url(self):
        return self._db_url

    @db_url.setter
    def db_url(self, val):
        if val and isinstance(val, str) and val.strip():
            self._db_url = val.strip().rstrip("/")
        else:
            self._db_url = None

    def is_configured(self):
        return bool(self.db_url)

    def _get_url(self, path):
        if not self.db_url:
            return None
        base = f"{self.db_url}/lineage_w_tracker/{self.passcode}/{path}.json"
        token = self._get_valid_token()
        if token:
            return f"{base}?auth={token}"
        return base

    def test_connection(self):
        """Test connection by writing a dummy status code."""
        url = self._get_url("status")
        if not url:
            return False, "Database URL is not configured."
        try:
            response = self.session.put(url, json={"online": True, "last_ping": "now"}, timeout=5)
            if response.status_code == 200:
                return True, "Connection successful."
            elif response.status_code == 401:
                return False, "401 Permission Denied (寫入權限被拒絕)：若 Firebase Rules 設為 auth != null，請在 [設定] 中填寫正確的 Firebase Web API Key。"
            return False, f"Server returned status code {response.status_code}: {response.text}"
        except Exception as e:
            return False, f"Request failed: {e}"

    def get_boss_states(self):
        """
        Fetch existing boss states from Firebase DB.
        Returns a dict of boss states or empty dict.
        """
        url = self._get_url("boss_states")
        if not url:
            return {}
        try:
            response = self.session.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data if isinstance(data, dict) else {}
            return {}
        except Exception as e:
            logger.error(f"Firebase get_boss_states failed: {e}")
            return {}

    @staticmethod
    def _encode_rtdb_key(key):
        """Encode characters forbidden in Firebase RTDB keys (., $, #, [, ], /) using percent-encoding."""
        s = str(key).strip()
        for ch, enc in (("%", "%25"), (".", "%2E"), ("$", "%24"), ("#", "%23"), ("[", "%5B"), ("]", "%5D"), ("/", "%2F")):
            s = s.replace(ch, enc)
        return s

    def update_boss_states(self, states):
        """Upload current boss states using non-destructive safe merge."""
        url = self._get_url("boss_states")
        if not url or not isinstance(states, dict):
            return False
        try:
            # First fetch current remote states to preserve existing active timestamps
            existing = self.get_boss_states()
            merged = {}
            if existing and isinstance(existing, dict):
                import urllib.parse
                for k, v in existing.items():
                    raw_k = urllib.parse.unquote(k)
                    if isinstance(v, dict):
                        merged[raw_k] = v

            for k, v in states.items():
                if isinstance(v, dict):
                    if k not in merged:
                        merged[k] = v
                    else:
                        # Only overwrite timestamps if new state actually has a timestamp
                        if v.get("next_spawn_time") or v.get("last_death_time") or v.get("last_spawn_time"):
                            merged[k].update(v)
                        else:
                            # Preserve existing non-empty fields
                            for field_k, field_v in v.items():
                                if field_v is not None or field_k not in merged[k]:
                                    merged[k][field_k] = field_v

            encoded_payload = {self._encode_rtdb_key(k): v for k, v in merged.items()}
            response = self.session.put(url, json=encoded_payload, timeout=5)
            if response.status_code != 200:
                logger.error(f"Firebase update_boss_states HTTP {response.status_code}: {response.text[:300]}")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Firebase update_boss_states failed: {e}")
            return False

    def update_boss_rules(self, rules):
        """Upload current boss rules."""
        url = self._get_url("boss_rules")
        if not url:
            return False
        try:
            response = self.session.put(url, json=rules, timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Firebase update_boss_rules failed: {e}")
            return False

    def push_chat_logs(self, logs):
        """Upload chat history list."""
        url = self._get_url("chat_history")
        if not url:
            return False
        try:
            # We overwrite the chat history with the latest buffer (e.g. last 100 messages)
            response = self.session.put(url, json=logs, timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Firebase push_chat_logs failed: {e}")
            return False

    def get_subscriptions(self):
        """
        Fetch push notification subscription tokens from Firebase.
        Returns a dict of subscriber subscriptions or empty dict.
        """
        url = self._get_url("subscriptions")
        if not url:
            return {}
        try:
            response = self.session.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data if data else {}
            return {}
        except Exception as e:
            logger.error(f"Firebase get_subscriptions failed: {e}")
            return {}

    def get_reports(self):
        """
        Fetch pending manual death reports submitted by users.
        Returns a dict of reports or empty dict.
        """
        url = self._get_url("reports")
        if not url:
            return {}
        try:
            response = self.session.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data if data else {}
            return {}
        except Exception as e:
            logger.error(f"Firebase get_reports failed: {e}")
            return {}

    def delete_report(self, report_id):
        """Delete a specific report after processing it."""
        url = self._get_url(f"reports/{report_id}")
        if not url:
            return False
        try:
            response = self.session.delete(url, timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Firebase delete_report failed: {e}")
            return False

    def clear_all_reports(self):
        """Clear the entire reports node."""
        url = self._get_url("reports")
        if not url:
            return False
        try:
            response = self.session.delete(url, timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Firebase clear_all_reports failed: {e}")
            return False

    def delete_boss_state(self, boss_name):
        """Delete a specific boss state from Firebase Realtime Database."""
        if not boss_name:
            return False
        import urllib.parse
        encoded_key = urllib.parse.quote(self._encode_rtdb_key(boss_name), safe="")
        url = self._get_url(f"boss_states/{encoded_key}")
        if not url:
            return False
        try:
            response = self.session.delete(url, timeout=5)
            logger.info(f"Deleted Firebase boss state for '{boss_name}': HTTP {response.status_code}")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Firebase delete_boss_state failed for '{boss_name}': {e}")
            return False

    def purge_stale_boss_states(self, active_rules):
        """Purge any boss state in Firebase that is not present in active_rules."""
        if not self.is_configured() or not active_rules:
            return
        active_names = set(r["name"] for r in active_rules if "name" in r)
        url = self._get_url("boss_states")
        if not url:
            return
        try:
            res = self.session.get(url, timeout=5)
            if res.status_code == 200 and res.json():
                states = res.json()
                import urllib.parse
                for k, v in states.items():
                    decoded_k = urllib.parse.unquote(k)
                    boss_name = (v.get("name") if isinstance(v, dict) else None) or decoded_k
                    if boss_name and boss_name not in active_names:
                        logger.info(f"Purging stale boss state '{boss_name}' from Firebase")
                        self.delete_boss_state(k)
        except Exception as e:
            logger.error(f"Failed to purge stale boss states: {e}")

    def push_app_check_config(self, site_key):
        """Sync App Check site key to Firebase so Web PWA automatically receives and applies it."""
        url = self._get_url("app_check_config")
        if not url:
            return False
        try:
            response = self.session.put(url, json={"siteKey": site_key}, timeout=5)
            logger.info(f"Pushed App Check config to Firebase: HTTP {response.status_code}")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Firebase push_app_check_config failed: {e}")
            return False
