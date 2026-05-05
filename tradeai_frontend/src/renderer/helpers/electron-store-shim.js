const Store = typeof window !== 'undefined' && window.require ? window.require('electron-store') : class {
  get() { return {}; }
  set() {}
  delete() {}
};

export default Store;
