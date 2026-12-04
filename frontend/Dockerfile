FROM node:24.22.0-alpine@sha256:429bdfbc204b4eabc6438e6d34e4e9d8dd2ca1df8289bcd78cdd3c5db387b7a5 AS build
ARG SOURCE_DATE_EPOCH
ARG CINENEST_BUILD_ID
ENV CINENEST_BUILD_ID=$CINENEST_BUILD_ID CINENEST_BUILD_CPUS=2 TOKIO_WORKER_THREADS=2 RAYON_NUM_THREADS=2
WORKDIR /source/frontend
ENV NEXT_TELEMETRY_DISABLED=1
COPY frontend/package.json frontend/package-lock.json ./
RUN npm install --global npm@11.19.1 && test "$(node --version)" = v24.22.0 && test "$(npm --version)" = 11.19.1 && npm ci
COPY frontend/ ./
COPY knowledge/styles/ /source/knowledge/styles/
COPY knowledge/tokens/ /source/knowledge/tokens/
RUN test -n "$SOURCE_DATE_EPOCH" && test -n "$CINENEST_BUILD_ID" && npm run build && mkdir -p .next/standalone/public && cp -R public/. .next/standalone/public/ && cp -R .next/static .next/standalone/.next/static && test -z "$(find .next/standalone -name '.env*' -print -quit)"
FROM node:24.22.0-alpine@sha256:429bdfbc204b4eabc6438e6d34e4e9d8dd2ca1df8289bcd78cdd3c5db387b7a5
ARG CINENEST_BUILD_ID
LABEL com.cinenest.packaging.snapshot=$CINENEST_BUILD_ID
WORKDIR /app
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 HOSTNAME=0.0.0.0
COPY --from=build --chown=10001:10001 /source/frontend/.next/standalone/ ./
RUN printf '%s\n' \
    'try {' \
    '  const port = Number(process.env.PORT);' \
    '  const backend = new URL(process.env.CINENEST_AUTH_ORIGIN);' \
    '  if (!Number.isInteger(port) || port < 1024 || port > 65535 || process.env.HOSTNAME !== '"'"'0.0.0.0'"'"') throw Error();' \
    '  if (process.env.CINENEST_ORIGIN_AUTH_MODE === '"'"'CLOUD_RUN'"'"') {' \
    '    const realm = process.env.CINENEST_FRONTEND_REALM;' \
    '    if (!['"'"'customer'"'"','"'"'staff'"'"'].includes(realm) || !process.env.K_REVISION' \
    '        || process.env.K_SERVICE !== `cinenest-${realm}-frontend-qualification`' \
    '        || !backend.hostname.startsWith(`cinenest-${realm}-serverless-qualification-`)' \
    '        || !/^cinenest-[a-z0-9-]+(?:\.[a-z0-9-]+)*\.run\.app$/.test(backend.hostname)' \
    '        || backend.protocol !== '"'"'https:'"'"' || backend.port || backend.pathname !== '"'"'/'"'"'' \
    '        || backend.username || backend.password || backend.search || backend.hash' \
    '        || process.env.CINENEST_AUTH_ORIGIN !== backend.origin' \
    '        || process.env.CINENEST_ORIGIN_AUDIENCE !== backend.origin' \
    '        || process.env.CINENEST_ORIGIN_INVOKER !== `cn-run-${realm}-frontend@project-f903a5f6-f535-4016-aae.iam.gserviceaccount.com`) throw Error();' \
    '  } else {' \
    '    if (process.env.CINENEST_ORIGIN_AUTH_MODE || process.env.K_SERVICE' \
    '        || backend.protocol !== '"'"'http:'"'"' || !['"'"'127.0.0.1'"'"','"'"'localhost'"'"','"'"'[::1]'"'"'].includes(backend.hostname)' \
    '        || !backend.port || Number(backend.port) < 1024 || backend.pathname !== '"'"'/'"'"'' \
    '        || backend.username || backend.password || backend.search || backend.hash) throw Error();' \
    '  }' \
    '  for (const [key,value] of Object.entries(process.env)) {' \
    '    if (!/^CINENEST_.*_(ENABLED|EXECUTION)$/.test(key) || value.toLowerCase() !== '"'"'true'"'"') continue;' \
    '    // Existing Staff OIDC may activate only after its independently approved provider inputs.' \
    '    if (key !== '"'"'CINENEST_STAFF_OIDC_ENABLED'"'"' || process.env.CINENEST_ORIGIN_AUTH_MODE !== '"'"'CLOUD_RUN'"'"'' \
    '        || process.env.CINENEST_FRONTEND_REALM !== '"'"'staff'"'"' || process.env.CINENEST_STAFF_OIDC_MODE !== '"'"'CONFIGURED'"'"'' \
    '        || !/^[A-Za-z0-9._:/-]{1,160}$/.test(process.env.CINENEST_STAFF_OIDC_APPROVAL_REF ?? '"'"''"'"')) throw Error();' \
    '    const authorization = new URL(process.env.CINENEST_STAFF_AUTHORIZATION_URI);' \
    '    if (authorization.protocol !== '"'"'https:'"'"' || authorization.username || authorization.password' \
    '        || authorization.search || authorization.hash) throw Error();' \
    '  }' \
    '} catch {' \
    '  console.error('"'"'Cloud Run frontend configuration unavailable or denied'"'"');' \
    '  process.exit(1);' \
    '}' \
    'await import('"'"'./server.js'"'"');' \
    > /app/start.mjs && chown 10001:10001 /app/start.mjs
USER 10001:10001
CMD ["node","start.mjs"]
