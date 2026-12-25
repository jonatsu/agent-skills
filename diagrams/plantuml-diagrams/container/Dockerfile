# syntax=docker/dockerfile:1

# Renders PlantUML diagrams to SVG that is byte-identical on every machine: every input below is pinned.
# Build:  podman build -t localhost/plantuml-diagrams:1.2026.10-1 -f Dockerfile .   (docker build works the same)
# Bump the tag's trailing revision (-1) by hand whenever this file changes in a way that can change an SVG.

# Base image: Eclipse Temurin 21 JRE on Ubuntu 24.04 (noble), pinned by the digest of its multi-architecture index.
# Look up a newer one with: podman pull docker.io/library/eclipse-temurin:21-jre-noble
#                           podman image inspect --format '{{.RepoDigests}}' docker.io/library/eclipse-temurin:21-jre-noble
# The index digest is the one that is not the digest of a single architecture; `podman manifest inspect` lists those.
ARG BASE_IMAGE=docker.io/library/eclipse-temurin:21-jre-noble@sha256:24993b031606539deb2743c4623a63285995177fcabbf8f99378a241dddab5f7

# Ubuntu archive snapshot every apt package comes from, as YYYYMMDDTHHMMSSZ in UTC. A later rebuild gets the same
# package versions. Pick a newer date from https://ubuntu.com/server/docs/how-to/software/snapshot-service/
ARG UBUNTU_SNAPSHOT=20261225T000000Z

# PlantUML release and the SHA-256 of its jar. Every SVG records this version, so a bump makes every committed SVG
# stale. Find the latest release and its checksum with: gh api repos/plantuml/plantuml/releases/latest
# (the `digest` field of the asset plantuml-<version>.jar)
ARG PLANTUML_VERSION=1.2026.10
ARG PLANTUML_SHA256=e9bc9e6b2eb715e8c0c929f3dcb5fc1923be13f37599b09c293c66d354e88686

# Graphviz source release and the SHA-256 of its tarball. Ubuntu's packaged Graphviz (2.42) lays diagrams out
# differently, so Graphviz is built from source. Releases and their .sha256 files:
# https://gitlab.com/graphviz/graphviz/-/packages (generic package graphviz-releases)
ARG GRAPHVIZ_VERSION=14.0.1
ARG GRAPHVIZ_SHA256=647e7d6aa60158347d3537aef16415a07b71be86c80df84a49dcafd398f54e76


FROM ${BASE_IMAGE} AS builder
ARG UBUNTU_SNAPSHOT
ARG PLANTUML_VERSION
ARG PLANTUML_SHA256
ARG GRAPHVIZ_VERSION
ARG GRAPHVIZ_SHA256

# Point apt at the snapshot. The base image's own source file names the live archive (and the security archive).
RUN sed -i "s|^URIs:.*|URIs: https://snapshot.ubuntu.com/ubuntu/${UBUNTU_SNAPSHOT}/|" /etc/apt/sources.list.d/ubuntu.sources \
    && apt-get update \
    && apt-get install --yes --no-install-recommends build-essential curl libexpat1-dev zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
RUN curl --fail --silent --show-error --location --output graphviz.tar.gz \
        "https://gitlab.com/api/v4/projects/4207231/packages/generic/graphviz-releases/${GRAPHVIZ_VERSION}/graphviz-${GRAPHVIZ_VERSION}.tar.gz" \
    && echo "${GRAPHVIZ_SHA256}  graphviz.tar.gz" | sha256sum --check - \
    && tar --extract --gzip --file graphviz.tar.gz \
    && cd "graphviz-${GRAPHVIZ_VERSION}" \
    && ./configure --prefix=/opt/graphviz --disable-static --disable-dependency-tracking \
    && make --jobs="$(nproc)" \
    && make install

RUN mkdir -p /opt/plantuml \
    && curl --fail --silent --show-error --location --output /opt/plantuml/plantuml.jar \
        "https://github.com/plantuml/plantuml/releases/download/v${PLANTUML_VERSION}/plantuml-${PLANTUML_VERSION}.jar" \
    && echo "${PLANTUML_SHA256}  /opt/plantuml/plantuml.jar" | sha256sum --check - \
    && chmod 0644 /opt/plantuml/plantuml.jar


FROM ${BASE_IMAGE}
ARG UBUNTU_SNAPSHOT
ARG PLANTUML_VERSION
ARG GRAPHVIZ_VERSION

LABEL org.opencontainers.image.title="plantuml-diagrams" \
      org.opencontainers.image.description="PlantUML ${PLANTUML_VERSION} with Graphviz ${GRAPHVIZ_VERSION} and DejaVu fonts, for reproducible SVG output" \
      org.opencontainers.image.licenses="MIT AND GPL-3.0-or-later"

# Fonts decide text widths, and so every layout. Install DejaVu only, and fail the build if any other family appears.
RUN sed -i "s|^URIs:.*|URIs: https://snapshot.ubuntu.com/ubuntu/${UBUNTU_SNAPSHOT}/|" /etc/apt/sources.list.d/ubuntu.sources \
    && apt-get update \
    && apt-get install --yes --no-install-recommends fontconfig fonts-dejavu-core libexpat1 zlib1g \
    && rm -rf /var/lib/apt/lists/* \
    && fc-cache --force \
    && fc-list \
    && test -z "$(fc-list | grep --invert-match --ignore-case dejavu)"

COPY --from=builder /opt/graphviz /opt/graphviz
COPY --from=builder /opt/plantuml /opt/plantuml

# Register Graphviz's plugins, which dot would otherwise try to do on first use, when the user cannot write them.
RUN /opt/graphviz/bin/dot -c

ENV LANG=C.UTF-8 \
    GRAPHVIZ_DOT=/opt/graphviz/bin/dot \
    PATH=/opt/graphviz/bin:${PATH}

# Since PlantUML 1.2026.7 a missing or broken dot silently switches to the Smetana layout engine, which changes the
# output. Fail the build unless PlantUML itself reports a working dot.
RUN java -jar /opt/plantuml/plantuml.jar --check-graphviz | tee /tmp/check-graphviz.txt \
    && grep --quiet "Installation seems OK" /tmp/check-graphviz.txt \
    && rm /tmp/check-graphviz.txt

RUN useradd --uid 10001 --user-group --no-create-home --shell /usr/sbin/nologin plantuml \
    && mkdir /data \
    && chown plantuml:plantuml /data

USER plantuml
WORKDIR /data
ENTRYPOINT ["java", "-jar", "/opt/plantuml/plantuml.jar"]
