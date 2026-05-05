import { useNavigate, useLocation, useParams, useSearchParams } from 'react-router-dom';
import { useMemo } from 'react';

export function useRouter() {
  const navigate = useNavigate();
  const location = useLocation();
  const params = useParams();
  const [searchParams] = useSearchParams();

  return useMemo(() => {
    const query = {
      ...params,
      ...Object.fromEntries(searchParams.entries()),
    };

    return {
      push: (path, as, options) => {
        if (typeof path === 'object') {
          // Handle { pathname: '/...', query: { ... } }
          const url = new URL(path.pathname, window.location.origin);
          if (path.query) {
            Object.entries(path.query).forEach(([key, value]) => {
              url.searchParams.set(key, value);
            });
          }
          navigate(url.pathname + url.search);
        } else {
          navigate(path);
        }
      },
      replace: (path) => navigate(path, { replace: true }),
      back: () => navigate(-1),
      pathname: location.pathname,
      query,
      asPath: location.pathname + location.search,
      events: {
        on: () => {},
        off: () => {},
        emit: () => {},
      },
    };
  }, [navigate, location, params, searchParams]);
}

