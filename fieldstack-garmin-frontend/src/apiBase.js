const normalizeBase = (value) => {
  if (!value) {
    return "";
  }
  return value.replace(/\/+$/, "");
};

export const API_BASE = normalizeBase(process.env.REACT_APP_API_BASE_URL);

export const apiUrl = (path) => {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${API_BASE}${normalizedPath}`;
};
