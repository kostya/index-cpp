FROM archlinux:latest

RUN pacman -Syu --noconfirm && \
    pacman -S --noconfirm \
        base-devel \
        git \
        wget \
        clang \
        lld \
        python \
        time \
        libatomic

ENV CC=clang
WORKDIR /opt

RUN wget -qO- https://www.circle-lang.org/download/circle_linux_x86_64.tgz | tar -xz
ENV PATH="/opt:${PATH}"

ARG cwk_version="0.1.1"
RUN curl -L https://github.com/bonninr/clangwerk/releases/download/v0.1.1/clangwerk-${cwk_version}-$(uname -m)-linux.tar.xz | tar -xJ \
    && mv /opt/clangwerk* /opt/cwk
ENV PATH="/opt/cwk/bin:$PATH"

ARG urustc_version="0.18.8"
RUN mkdir -p /opt/urustc && \
    wget -qO- https://github.com/urustc/urustc/releases/download/v${urustc_version}/urustc-v${urustc_version}-linux-x86_64.tar.gz | \
    tar -xz -C /opt/urustc --strip-components=1
ENV PATH="/opt/urustc/bin:${PATH}"

ARG ftlc_version="0.6.0"
RUN curl -L https://github.com/rysana-os/ftlc/releases/download/${ftlc_version}/ftlc-x64-linux > /usr/local/bin/ftlc \
    && chmod +x /usr/local/bin/ftlc
