import unittest

import numpy as np
import pandas as pd

from scripts.run_v2_multiseed import isolate_official_splits, make_preprocessor, select_threshold


class ProtocolTests(unittest.TestCase):
    def test_exact_feature_duplicates_cannot_cross_split(self):
        train = pd.DataFrame({"x": [1, 1, 2], "attack_cat": ["Normal"] * 3, "label": [0] * 3})
        test = pd.DataFrame({"x": [2, 3], "attack_cat": ["Normal"] * 2, "label": [0] * 2})
        train_out, test_out = isolate_official_splits(train, test)
        self.assertEqual(train_out["x"].tolist(), [1, 2])
        self.assertEqual(test_out["x"].tolist(), [3])

    def test_scaling_does_not_fit_future_tasks(self):
        tasks = [{"X_train": pd.DataFrame({"x": [0., 2.]})},
                 {"X_train": pd.DataFrame({"x": [100., 300.]})}]
        preprocessor = make_preprocessor(tasks)
        self.assertEqual(preprocessor.named_transformers_["num"].scale_[0], 1.)

    def test_threshold_uses_validation_only(self):
        class Model:
            def predict_proba(self, scores):
                return np.column_stack([1 - scores, scores])

        task = {"X_val_t": np.array([0.6, 0.8]), "y_val": np.array([0, 1])}
        self.assertEqual(select_threshold(Model(), [task], [0.5, 0.7]), 0.7)
        self.assertGreater(select_threshold(Model(), [task], [0.5]), 1.0)
