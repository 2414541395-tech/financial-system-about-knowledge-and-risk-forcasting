from django.db.backends.mysql import base, features


class DatabaseFeatures(features.DatabaseFeatures):
    @property
    def minimum_database_version(self):
        return None


class DatabaseWrapper(base.DatabaseWrapper):
    features_class = DatabaseFeatures
