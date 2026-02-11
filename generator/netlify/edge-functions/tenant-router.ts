const SLUG_RE = /^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$/;

export default async (request: Request) => {
  const url = new URL(request.url);
  const host = (request.headers.get("host") || "").split(":")[0];
  const parts = host.split(".");

  // 解析 tenant:
  // brand1.yourdomain.com => parts.length >= 3 => tenant=brand1
  // yourdomain.com / www.yourdomain.com => tenant=default
  let tenant = "default";

  if (parts.length >= 3) {
    tenant = parts[0].toLowerCase();
  } else if (parts[0]?.toLowerCase() === "www") {
    tenant = "default";
  }

  // 安全过滤：非法 tenant 直接回 default
  if (!SLUG_RE.test(tenant)) tenant = "default";

  // 处理 path
  let path = url.pathname;
  if (path === "/") path = "/index.html";

  // 尝试读取租户路径
  const rewritten = new URL(request.url);
  rewritten.pathname = `/sites/${tenant}${path}`;

  let resp = await fetch(rewritten, request);

  // 如果租户不存在或文件不存在，fallback 到 default
  if (resp.status === 404 && tenant !== "default") {
    const fallback = new URL(request.url);
    fallback.pathname = `/sites/default${path}`;
    resp = await fetch(fallback, request);
  }

  // 如果还是 404，就返回 default 的 404
  if (resp.status === 404) {
    const notFound = new URL(request.url);
    notFound.pathname = `/sites/default/404.html`;
    resp = await fetch(notFound, request);
  }

  return resp;
};
