FROM python:3.8-slim-buster

WORKDIR /app

COPY src/evidently/requirements.txt requirements.txt

RUN pip3 install -r requirements.txt

COPY src/evidently/app.py .
COPY src/evidently/config.yml .
ADD data/evidently/datasets ./datasets

CMD [ "python3", "-m" , "flask", "run", "--host=0.0.0.0", "--port=8085"]