/* Public workspace: session memory only, with no account or network adapter. */
(() => {
  'use strict';
  const values = new Map(), listeners = new Set();
  const localSession = Object.freeze({uid: 'public-session'});
  const status = () => ({user: null, localSession, mode: 'public', phase: 'local', pending: 0, paused: false, background: false, error: null});
  const emit = (key, oldValue) => {
    const newValue = values.get(key) ?? null;
    if (oldValue === newValue) return;
    window.dispatchEvent(new StorageEvent('storage', {key, oldValue, newValue}));
    for (const fn of listeners) fn(key, newValue);
  };
  const storage = {
    getItem: key => values.get(String(key)) ?? null,
    setItem(key, value) { values.set(String(key), String(value)); },
    async setConfirmed(key, value) { key=String(key); const old=storage.getItem(key); storage.setItem(key,value); emit(key,old); },
    removeItem(key) { values.delete(String(key)); },
    clear() { values.clear(); },
    key: index => [...values.keys()][index] ?? null,
    get length() { return values.size; }
  };
  window.ScholarStorage = storage;
  window.ScholarSync = {
    ready: Promise.resolve(), status, allowed: () => true,
    flush: async () => {}, requireAccount() {},
    subscribe(fn) { listeners.add(fn); return () => listeners.delete(fn); },
    error(message) { console.error(message); },
    connectionRestored() {}, connect() {},
    get transport() { return null; }
  };
})();
