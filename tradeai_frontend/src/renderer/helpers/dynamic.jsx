import React, { Suspense, lazy } from 'react';

const dynamic = (importFn, options = {}) => {
  const load = typeof importFn === 'function' ? importFn : () => importFn;
  const LazyComponent = lazy(load);
  return (props) => (
    <Suspense fallback={options.loading ? <options.loading /> : null}>
      <LazyComponent {...props} />
    </Suspense>
  );
};

export default dynamic;

