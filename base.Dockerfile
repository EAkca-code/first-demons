FROM node:22.21.1-bookworm-slim

RUN apt-get update && apt-get install -y \
  ca-certificates \
  python3 \
  git \
  build-essential \
  bash \
  sudo \
  ripgrep \
  vim \
  --no-install-recommends && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /root/.grok && chmod 700 /root/.grok
