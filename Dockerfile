FROM python:3.10-slim-bullseye
RUN apt update && apt install -y build-essential python3-dev nano vim
RUN pip3 install pipenv && mkdir /config
ADD . /TDP-Rules-Engine
WORKDIR /TDP-Rules-Engine
RUN pip3 install -r requirements.txt
ARG PORT=5700
ENV PORT_NUMBER=$PORT
EXPOSE $PORT_NUMBER
ARG DEBUG=False
ENV DEBUG_MODE=$DEBUG
ARG CONSUL_HOST=None
ARG CONSUL_PORT=None
ARG CONSUL_PATH=None
ARG CONSUL_HTTP=None
ENV CONSUL_HOST=$CONSUL_HOST
ENV CONSUL_PORT=$CONSUL_PORT
ENV CONSUL_PATH=$CONSUL_PATH
ENV CONSUL_HTTP_SCHEME=$CONSUL_HTTP
ARG RE_CONFIG_PATH=None
ENV RE_CONFIG_PATH=$RE_CONFIG_PATH
ENV OTEL_RESOURCE_ATTRIBUTES=service.name=pathfinder-tdp-rules-engine
ENV OTEL_EXPORTER_OTLP_ENDPOINT=$SIGNOZ_ENDPOINT
RUN opentelemetry-bootstrap --action=install
CMD opentelemetry-instrument --traces_exporter otlp_proto_http --metrics_exporter otlp_proto_http python3 run.py -p $PORT_NUMBER -d $DEBUG_MODE

