FROM archlinux:latest

RUN pacman -Syu --noconfirm && \
    pacman -S --noconfirm \
        base-devel \
        git \
        wget \
        clang \
        lld \
        python \
        ruby

ENV CC=clang
WORKDIR /opt

ARG urustc_version="0.18.8"
RUN archive="urustc-v${urustc_version}-linux-x86_64.tar.gz" && \
    url="https://github.com/urustc/urustc/releases/download/v${urustc_version}" && \
    wget -q "$url/$archive" "$url/SHA256SUMS" && \
    awk -v file="$archive" '$2 == file' SHA256SUMS | sha256sum -c - && \
    mkdir -p /opt/urustc && \
    tar -xzf "$archive" -C /opt/urustc --strip-components=1 && \
    rm "$archive" SHA256SUMS

ENV PATH="/opt/urustc/bin:${PATH}"

RUN wget -qO- https://www.circle-lang.org/download/circle_linux_x86_64.tgz | tar -xz
ENV PATH="/opt:${PATH}"

ARG ftlc_version="0.5.5"
RUN curl -L https://github.com/rysana-os/ftlc/releases/download/${ftlc_version}/ftlc-x64-linux > /usr/local/bin/ftlc \
	&& chmod +x /usr/local/bin/ftlc

RUN pacman -S --noconfirm time libatomic
