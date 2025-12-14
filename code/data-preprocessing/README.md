# Steps to preprocess data

1. change `dataset_number` in shared.py.
1. create a treemap.json in `code/frontend/public/dataset/{dataset number}`
1. generate bell curves, add to children.
1. generate sharp changes, add to children.
1. generate threshold events (no longer used in the frontend).
1. use add_categories_count to generate children with categories count, replace the children in treemap.json.
1. generate hourly data, save in `code/frontend/public/dataset/{dataset number}/reading_by_hour.json`
