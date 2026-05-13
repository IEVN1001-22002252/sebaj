class Config:
    SQLALCHEMY_TRACK_MODIFICATIONS = False

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = (
        "mysql+pymysql://sebaj:sebaj.123@localhost/sebaj"
    )

config = {
    'development': DevelopmentConfig
}
