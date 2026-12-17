// Firebase Authentication (Google + Email/Password). Exposes window.VPAuth to app.js; resolves null when Firebase is not configured.
const cfg = window.FIREBASE_CONFIG;
if (!cfg || !cfg.apiKey || cfg.apiKey.startsWith('YOUR')) {
  window.__vpAuthResolve(null);
} else {
  const V = '10.14.1', base = `https://www.gstatic.com/firebasejs/${V}/`;
  const [{ initializeApp }, A] = await Promise.all([import(base + 'firebase-app.js'), import(base + 'firebase-auth.js')]);
  const auth = A.getAuth(initializeApp(cfg));
  const api = {
    user: () => auth.currentUser,
    getToken: async () => (auth.currentUser ? auth.currentUser.getIdToken() : null),
    google: () => A.signInWithPopup(auth, new A.GoogleAuthProvider()),
    signin: (email, pw) => A.signInWithEmailAndPassword(auth, email, pw),
    signup: async (name, email, pw) => { const c = await A.createUserWithEmailAndPassword(auth, email, pw); if (name) await A.updateProfile(c.user, { displayName: name }); return c; },
    signOut: () => A.signOut(auth),
  };
  await new Promise(r => { const off = A.onAuthStateChanged(auth, () => { off(); r(); }); });
  window.__vpAuthResolve(api);
}
