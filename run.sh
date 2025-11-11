#!/bin/bash
export FLASK_APP=app.py
export FLASK_ENV=development
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py