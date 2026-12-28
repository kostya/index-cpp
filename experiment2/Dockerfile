FROM archlinux:latest

RUN pacman -Syu --noconfirm && \
    pacman -S --noconfirm \
        base-devel \
        git \
        wget \
        clang \
        lld \
        ruby && \
    pacman -Scc --noconfirm

ENV CC=clang
WORKDIR /opt

ARG gm_version="0.13.12"
RUN mkdir -p /opt/cppgm && \
    wget -qO- https://github.com/vishvananda/cppgm/releases/download/v${gm_version}/cppgm-v${gm_version}-linux-x86_64.tar.gz | \
    tar -xz -C /opt/cppgm --strip-components=1

ENV PATH="/opt/cppgm/bin:${PATH}"

RUN wget -qO- https://www.circle-lang.org/download/circle_linux_x86_64.tgz | tar -xz
ENV PATH="/opt:${PATH}"

ARG ftlc_version="0.4.28"
RUN curl -L https://github.com/rysana-os/ftlc/releases/download/${ftlc_version}/ftlc-x64-linux > /usr/local/bin/ftlc \
	&& chmod +x /usr/local/bin/ftlc
