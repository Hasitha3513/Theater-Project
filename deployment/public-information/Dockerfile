FROM node:24.22.0-alpine@sha256:429bdfbc204b4eabc6438e6d34e4e9d8dd2ca1df8289bcd78cdd3c5db387b7a5
WORKDIR /app
ENV NODE_ENV=production
COPY --chown=0:0 server.mjs ./server.mjs
COPY --chown=0:0 site/ ./site/
USER 10001:10001
ENTRYPOINT []
EXPOSE 8080
CMD ["node","--max-old-space-size=128","server.mjs"]
