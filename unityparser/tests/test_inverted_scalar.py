import py
import pytest

from unityparser.utils import UnityDocument


class TestInvertedScalarLoading:

    def test_inverted_scalar_loading_ok(self, fixtures, tmpdir):
        base_file_path = py.path.local(fixtures['InvertedScalar.dll.meta'])
        doc = UnityDocument.load_yaml(str(base_file_path))
        assert doc.entry['PluginImporter']['platformData'][0]['first']['Any'] is None

    @pytest.mark.parametrize('preserve_types', [False, True])
    def test_empty_key_with_nested_mapping(self, tmpdir, preserve_types):
        asset = tmpdir.join('ComputeShader.asset')
        asset.write("""%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!72 &7200000
ComputeShader:
  variantMap:
  - :
      serializedVersion: 2
      cbVariantIndices:
      - 0
  - : {serializedVersion: 3}
  - Other: {serializedVersion: 4}
""")
        doc = UnityDocument.load_yaml(str(asset), try_preserve_types=preserve_types)
        variants = doc.entry.variantMap
        assert variants[0][None]['cbVariantIndices'] == ([0] if preserve_types else ['0'])
        assert variants[1][None]['serializedVersion'] == (3 if preserve_types else '3')
        assert variants[2]['Other']['serializedVersion'] == (4 if preserve_types else '4')

        doc.dump_yaml()
        reloaded = UnityDocument.load_yaml(str(asset), try_preserve_types=preserve_types)
        assert reloaded.entry.variantMap == variants
