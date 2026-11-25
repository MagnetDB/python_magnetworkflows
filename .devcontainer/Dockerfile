# MagnetTools image: Debian trixie with MagnetTools 1.2.6 already installed
# (python3-magnettools, local repository /opt/magnettools/debs).
FROM ghcr.io/feelpp/magnettools-db:1.2.6-4-amd64


USER root

# Avoid warnings by switching to noninteractive
ENV DEBIAN_FRONTEND=noninteractive \
    LANG=en_US.UTF-8 \
    LANGUAGE=en_US.UTF-8 \
    LC_ALL=C.UTF-8 \
    OMPI_MCA_btl_vader_single_copy_mechanism=none

# This Dockerfile adds a non-root user with sudo access. Use the "remoteUser"
# property in devcontainer.json to use it. On Linux, the container user's GID/UIDs
# will be updated to match your local UID/GID (when using the dockerFile property).
# See https://aka.ms/vscode-remote/containers/non-root-user for details.
ARG USERNAME=feelpp
ARG USER_UID=1000
ARG USER_GID=$USER_UID

# for singularity
ARG SVERSION=3.7.4
ARG GVERSION=1.14.12
ARG OS=linux
ARG ARCH=amd64

# Avoid warnings by switching to noninteractive
ENV DEBIAN_FRONTEND=noninteractive

# Setup demo environment variables
ENV LANG=en_US.UTF-8 \
    LANGUAGE=en_US.UTF-8 \
    LC_ALL=C.UTF-8


# install Feelpp from the Feelpp Debian repository (trixie, channel latest),
# see https://docs.feelpp.org/user/latest/install/get.html
RUN apt update \
    && apt install -y lsb-release \
    && apt install -y debian-keyring curl wget gpg sudo  bash-completion tree coreutils openssh-client \
    && install -d -m 0755 /etc/apt/keyrings \
    && wget -qO - http://apt.feelpp.org/feelpp-archive-keyring.gpg > /etc/apt/keyrings/feelpp.gpg \
    && echo "deb [signed-by=/etc/apt/keyrings/feelpp.gpg] http://apt.feelpp.org/debian/trixie trixie latest" \
        > /etc/apt/sources.list.d/feelpp.list \
    && apt update \
    && cp /usr/share/keyrings/debian-maintainers.gpg /etc/apt/trusted.gpg.d \
    && apt-get update \
    && apt-get -y install --no-install-recommends apt-utils dialog 2>&1 \
    && apt-get -y install git iproute2 procps lsb-release iputils-ping nmap \
    #\
    && apt-get -y install build-essential python3-minimal libpython3-dev \
    && apt-get -y install python-is-python3 python3-pip python3-venv python3-jinja2 \
    && apt-get -y install python3-bandit python3-pytest \
    && apt-get -y install python3-matplotlib \
    && apt-get -y install python3-statsmodels \
    && apt-get -y install python3-pandas python3-seaborn \
    && apt-get -y install python3-numpy python3-scipy \
    && apt-get -y install python3-nlopt python3-tabulate \
    && apt-get -y install python3-pip python-is-python3 \
    && apt-get -y install python3-pint \
    && apt-get -y install python3-decouple python3-requests python3-natsort \
    && apt-get -y install python3-iapws \
    && apt-get -y install zutty \
    && apt-get -y install texlive-latex-base texlive-latex-extra dvipng \
    # \
    && apt-get -y install feelpp-quickstart feelpp-data \
    feelpp-mor \
    feelpp-mor-casestudies  \
    feelpp-toolboxes \
    feelpp-toolboxes-coefficientformpdes \
    feelpp-toolboxes-data\
    feelpp-toolboxes-electric \
    feelpp-toolboxes-fluid \
    feelpp-toolboxes-heat \
    feelpp-toolboxes-heatfluid \
    feelpp-toolboxes-solid \
    feelpp-toolboxes-thermoelectric \
    feelpp-tools \
    python3-feelpp \
    python3-feelpp-mor \
    python3-feelpp-toolboxes \
    python3-feelpp-toolboxes-coefficientformpdes \
    python3-feelpp-toolboxes-core \
    python3-feelpp-toolboxes-electric \
    python3-feelpp-toolboxes-fluid \
    python3-feelpp-toolboxes-heat \
    python3-feelpp-toolboxes-solid \
    python3-feelpp-toolboxes-thermoelectric

# uv, used by setup-uv.sh
COPY --from=ghcr.io/astral-sh/uv:0.13.5 /uv /uvx /bin/

#set up user so that we do not run as root
RUN groupadd --gid ${USER_GID} ${USERNAME} \
    && useradd -m -s /bin/bash --uid ${USER_UID} --gid ${USER_GID} -G sudo,video ${USERNAME} \
    && mkdir -p  /etc/sudoers.d/ \
    && echo "${USERNAME} ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/${USERNAME} \
    && mkdir -p /home/${USERNAME}/.ssh/ \
    && ssh-keyscan github.com >> /home/${USERNAME}/.ssh/known_hosts \
    && chown -R ${USER_UID}:${USER_GID} /home/${USERNAME}/.ssh

# Switch back to dialog for any ad-hoc use of apt-get
ENV DEBIAN_FRONTEND=dialog

# install visidata in virtual env for $USERNAME

# Define user
USER ${USERNAME}
ENV HOME=/home/${USERNAME}

# set alias, OpenMP Threads and OpenBLAS (threads should be 1 to ensure performance)
RUN echo "alias cp='cp -i'" > $HOME/.bash_aliases && \
    echo "alias egrep='egrep --color=auto'" >> $HOME/.bash_aliases && \
    echo "alias fgrep='fgrep --color=auto'" >> $HOME/.bash_aliases && \
    echo "alias grep='grep --color=auto'" >> $HOME/.bash_aliases && \
    echo "alias ls='ls --color=auto'" >> $HOME/.bash_aliases && \
    echo "alias mv='mv -i'" >> $HOME/.bash_aliases && \
    echo "alias rm='rm -i'" >> $HOME/.bash_aliases



