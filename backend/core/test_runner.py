from django.test.runner import DiscoverRunner


class PawsettleDiscoverRunner(DiscoverRunner):
    default_test_labels = [
        "apps.users",
        "apps.pets",
        "apps.claims",
    ]

    def build_suite(self, test_labels=None, **kwargs):
        labels = test_labels or self.default_test_labels
        return super().build_suite(test_labels=labels, **kwargs)
