FROM nvidia/cuda:11.8.0-cudnn8-devel-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y \
    python3 python3-pip git wget ffmpeg \
    libglib2.0-0 libsm6 libxext6 libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies
RUN pip3 install --no-cache-dir \
    runpod \
    torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 \
    opencv-python-headless \
    numpy pillow requests

# Clone LivePortrait
RUN git clone https://github.com/KwaiVGI/LivePortrait.git /app/LivePortrait
WORKDIR /app/LivePortrait
RUN pip3 install --no-cache-dir -r requirements.txt

# Download model weights
RUN python3 -c "from huggingface_hub import snapshot_download; snapshot_download('KwaiVGI/LivePortrait', local_dir='./pretrained_weights')"

# Copy handler
COPY handler.py /app/handler.py
WORKDIR /app

CMD ["python3", "handler.py"]
