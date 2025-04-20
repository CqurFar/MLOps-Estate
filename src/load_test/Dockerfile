FROM locustio/locust
RUN pip3 install pandas==2.2.1
COPY ./src/load_test/locustfile.py /mnt/locust/locustfile.py
COPY ./src/load_test/load_test_data.csv /mnt/locust/load_test_data.csv
EXPOSE 8089
CMD ["-f", "/mnt/locust/locustfile.py", "--host", "92.255.109.54:8004"]