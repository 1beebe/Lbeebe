const CANONICAL_HOST = "lbeebe.com";

function isSiteHost(hostname) {
  const host = hostname.toLowerCase();
  return host === CANONICAL_HOST || host === `www.${CANONICAL_HOST}`;
}

// Plain-text files like llms.txt are UTF-8, but the asset server sends them
// without a charset, so browsers show "·" as "Â·". Add the charset.
function withUtf8Text(response) {
  const type = response.headers.get("Content-Type") || "";
  if (!type.startsWith("text/plain") || /charset=/i.test(type)) {
    return response;
  }
  const fixed = new Response(response.body, response);
  fixed.headers.set("Content-Type", "text/plain; charset=utf-8");
  return fixed;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const host = url.hostname.toLowerCase();
    const needsRedirect =
      isSiteHost(host) && (host !== CANONICAL_HOST || url.protocol === "http:");

    if (needsRedirect) {
      url.hostname = CANONICAL_HOST;
      url.protocol = "https:";
      url.port = "";
      return new Response(null, {
        status: 301,
        headers: { Location: url.href },
      });
    }

    const response = await env.ASSETS.fetch(request);
    return withUtf8Text(response);
  },
};
