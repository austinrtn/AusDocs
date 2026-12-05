py_depnds=("questionary" "rich")

justfile_url="https://raw.githubusercontent.com/austinrtn/AusDocs/refs/heads/master/justfile"
yaml_file="https://raw.githubusercontent.com/austinrtn/AusDocs/refs/heads/master/ausdocs.yaml"

echo "Downloading..."
#curl "$justfile_url" >> "justfile"
#curl "$yaml_file" >> "ausdocs.yaml"

echo "Installing dependencies..."
python -m venv venv
source venv/bin/activate
python -m pip install "${py_depnds[@]}" >> /dev/null
