
import os
import sys
import tempfile
from src.main import main


def test_full_pipeline():
    source = (
        "# Test config\n"
        "def PORT := 8080;\n"
        'host = @"localhost"\n'
        "port = |PORT|\n"
        'ips = (list @"1.1.1.1" @"2.2.2.2")\n'
    )

    with tempfile.NamedTemporaryFile(
        mode='w', suffix='.ucfg', delete=False
    ) as f:
        f.write(source)
        input_path = f.name

    output_path = input_path + '.toml'

    try:
        sys.argv = ['main', '-i', input_path, '-o', output_path]
        main()

        with open(output_path) as f:
            result = f.read()

        assert 'host = "localhost"' in result
        assert 'port = 8080' in result
        assert 'ips = ["1.1.1.1", "2.2.2.2"]' in result
    finally:
        os.unlink(input_path)
        if os.path.exists(output_path):
            os.unlink(output_path)