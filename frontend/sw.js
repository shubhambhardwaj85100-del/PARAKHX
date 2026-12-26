self.addEventListener("fetch", e => e.respondWith(fetch(e.request).catch(() => new Response("Internet नहीं है", {headers: {"Content-Type": "text/plain;charset=utf-8"}}))));
