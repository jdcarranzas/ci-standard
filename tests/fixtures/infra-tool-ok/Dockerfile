# Base image by digest from versions.env (build-args-file + build-args): without it, FROM is empty and the build fails.
ARG BASE_IMAGE
FROM ${BASE_IMAGE} AS build
ARG UNUSED_KEY
RUN test -z "${UNUSED_KEY}" && echo built > /tmp/built

FROM ${BASE_IMAGE}
COPY --from=build /tmp/built /built
USER nobody
CMD ["cat", "/built"]
