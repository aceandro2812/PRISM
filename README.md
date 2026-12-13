# PRISM v2

PRISM compares a frozen model editing its own tool-failure feedback suffix
with a larger offline editor. The target generates every evaluated next
action. The repository includes an offline mock workflow and offline report
generation. See the [research protocol](docs/PRISM-Research-Plan.md).

- [Fixture contract v1](contracts/v1/README.md) and [synthetic pair](examples/dev)
- [Development environment and hooks](tooling/README.md)
- [Mock notebook](notebooks/prism-mock-colab.ipynb), [Transformers pilot](notebooks/prism-real-pilot-colab.ipynb), [Ollama Colab pilot](notebooks/prism-ollama-colab.ipynb), and [offline deployment](tooling/offline-deployment.md)
- [Data card](DATA_CARD.md), [methods draft](paper/methods.md), and [prior-art review](paper/prior-art-notes.md)
- [Technical plan](docs/PRISM-Technical-Plan.md) and [decision log](decisions.md)
- [Implementation scratchpad](SCRATCHPAD.md)

The mock workflow uses synthetic records. Keep sealed fixture data,
experiment journals, checkpoint weights and private scorer answers outside
the development checkout and MCP.
