// worker.js: Cloudflare hands out the files in public/ by itself. Only an address that matches no file comes here.
export default { fetch: () => new Response('Not found', { status: 404 }) };
