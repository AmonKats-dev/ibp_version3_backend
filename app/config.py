import configparser
import json
import logging
import os
from functools import lru_cache


class Config:
    def __init__(self, **kwargs):
        self.brand_name = 'HMS REST API'
        self.secret_key = 'xs4G5ZD9SwNME6nWRWrK_aq6Yb9H8VJpdwCzkTErFPw='
        self.token_expiration = 3600
        self.database_url = None
        self.log_level = "DEBUG"
        self.track_modifications = False
        self.mail_server = ''
        self.mail_port = 25
        self.mail_username = ''
        self.mail_password = ''
        self.mail_use_tls = False
        self.mail_use_ssl = False
        self.mail_default_sender = ''


@lru_cache(maxsize=16)
def setup_schema():
    SCHEMA_FILE = os.path.join(
        os.path.dirname(os.path.realpath(__file__)),
        '../conf/schema.json')
    try:
        with open(SCHEMA_FILE, 'r') as schema:
            schema = json.load(schema)
            return schema
    except FileNotFoundError:
        logging.error("schema file not found.")
        return {}


def setup_config(app_env=None):
    config = Config()
    APP_ENV = os.environ.get('APP_ENV') or app_env or 'local'
    INI_FILE = os.path.join(
        os.path.dirname(os.path.realpath(__file__)),
        '../conf/{}.ini'.format(APP_ENV))

    FEATURES_FILE = os.path.join(
        os.path.dirname(os.path.realpath(__file__)),
        '../conf/features.json')

    CONFIG = configparser.ConfigParser()
    CONFIG.read(INI_FILE)

    try:
        with open(FEATURES_FILE) as f:
            config.features_config = json.load(f)
    except FileNotFoundError:
        logging.error("features config not found.")
        config.features_config = {}

    if app_env == 'test':
        basedir = os.path.abspath(os.path.dirname(__file__))
        config.database_url = 'sqlite:////' + os.path.join(basedir, '../tests/test_app.db')
        config.broker = 'memory://'
        config.backend = 'cache+memory://'
        return config

    # Database: prefer DATABASE_URL (Railway, etc.); else [mysql] in INI
    db_url = os.environ.get('DATABASE_URL') or os.environ.get('MYSQL_URL')
    if db_url:
        if db_url.startswith('mysql://') and 'mysqlconnector' not in db_url:
            db_url = db_url.replace('mysql://', 'mysql+mysqlconnector://', 1)
        config.database_url = db_url
    elif 'mysql' in CONFIG:
        MYSQL = CONFIG['mysql']
        DB_CONFIG = (MYSQL['user'], MYSQL['password'], MYSQL['host'], MYSQL['port'], MYSQL['database'])
        config.database_url = "mysql+mysqlconnector://%s:%s@%s:%s/%s" % DB_CONFIG

    # Logging: INI [logging] or LOG_LEVEL env or default
    if 'logging' in CONFIG:
        config.log_level = CONFIG['logging']['level']
    else:
        config.log_level = os.environ.get('LOG_LEVEL', 'DEBUG')

    # JWT: INI [jwt] or JWT_EXPIRATION env or default
    if 'jwt' in CONFIG:
        raw = CONFIG['jwt'].get('token_expiration', '3600')
        config.token_expiration = int(raw) if int(raw) > 0 else False
    else:
        config.token_expiration = int(os.environ.get('JWT_EXPIRATION', '3600') or 3600)

    # Celery: INI [celery] or REDIS_URL / CELERY_BROKER_URL / CELERY_RESULT_BACKEND or default
    redis_url = os.environ.get('REDIS_URL') or os.environ.get('CELERY_BROKER_URL')
    if 'celery' in CONFIG:
        config.broker = CONFIG['celery']['broker']
        config.backend = CONFIG['celery']['backend']
    elif redis_url:
        config.broker = redis_url
        config.backend = os.environ.get('CELERY_RESULT_BACKEND') or redis_url
    else:
        config.broker = os.environ.get('CELERY_BROKER_URL', 'redis://localhost:6379/0')
        config.backend = os.environ.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')

    # Mail: INI [mail] or keep Config defaults
    if 'mail' in CONFIG:
        MAIL = CONFIG['mail']
        config.mail_server = MAIL.get('mail_server', '')
        config.mail_port = MAIL.get('mail_port', '25')
        config.mail_username = MAIL.get('mail_username', '')
        config.mail_password = MAIL.get('mail_password', '')
        config.mail_default_sender = MAIL.get('mail_default_sender', '')
        config.mail_use_tls = MAIL.get('mail_use_tls', 'False') == 'True'
        config.mail_use_ssl = MAIL.get('mail_use_ssl', 'False') == 'True'

    return config
