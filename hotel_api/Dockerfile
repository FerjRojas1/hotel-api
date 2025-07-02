FROM python

WORKDIR /app

COPY /src .

RUN pip install  --no-cache-dir psycopg pyjwt flask marshmallow sqlalchemy flask-sqlalchemy flask-marshmallow marshmallow-sqlalchemy flask_jwt_extended psycopg2-binary


CMD ["python" , "run.py"]

