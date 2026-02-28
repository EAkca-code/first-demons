FROM swe-arena-base

ENV COMMIT_HASH=da3c1ed27eda275985322f78b2f42bb16dd924a9
ENV REPO_URL=https://github.com/qwakeley-teachx/zed-base.git
ENV REPO_NAME=zed-base

WORKDIR /testbed/${REPO_NAME}

RUN git init && \
  git remote add origin ${REPO_URL} && \
  git fetch --depth 1 origin ${COMMIT_HASH} && \
  git checkout FETCH_HEAD && \
  git remote remove origin

RUN chmod -R 777 /testbed/${REPO_NAME}
