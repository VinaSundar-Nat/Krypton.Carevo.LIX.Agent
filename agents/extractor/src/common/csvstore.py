import os
from dataclasses import  asdict
from typing import List
from model.linkedin import JobListing
import pandas as pd


class CSVStorage:
    """Handles saving extracted data to a CSV file using pandas."""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def save(self, jobs: List[JobListing]) -> None:
        if not jobs:
            return

        file_exists = os.path.isfile(self.file_path)

        # Ensure directory exists
        os.makedirs(os.path.dirname(self.file_path) or '.', exist_ok=True)

        # Convert list of dataclasses to a pandas DataFrame
        df = pd.DataFrame([asdict(job) for job in jobs])

        # Append to CSV, only write headers if the file doesn't exist
        df.to_csv(self.file_path, mode='a', index=False, header=not file_exists, encoding='utf-8')