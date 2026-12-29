# Signal Cult documentation and source assembly

[Signal Cult for VCV Rack](https://docs.signal-cult.works/) · [Downloads and issues](https://github.com/rewired/signal-cult-rack) · [2.2.3 release](https://github.com/rewired/signal-cult-rack/releases/tag/v2.2.3)

## Choose a checkout

| Repository | Contents |
| --- | --- |
| [signal-cult-rack-plugin](https://github.com/rewired/signal-cult-rack-plugin) | Combined Audio, Video and Link plugin, Shared Kit, Link desktop, Rack test host, two bundled Filter Rite examples |
| [signal-cult-docs](https://github.com/rewired/signal-cult-docs) | Site, manuals, LFS media, assembly and release tools |
| [signal-cult-patches](https://github.com/rewired/signal-cult-patches) | Standalone examples, generators and guides |
| [signal-cult-patchport](https://github.com/rewired/signal-cult-patchport) | Independent Windows plugin, worker and Patchport manual |

For a Rack build, clone only the plugin repository with `--recursive`. The plugin owns the common CSS tokens embedded by Link desktop. The assembled manual builder reads the same file.

## Assemble a local workspace

Install Git LFS and Python 3.10 or later. Run these commands from a new directory. The destination must be unused.

```sh
git lfs install
git clone https://github.com/rewired/signal-cult-rack-plugin.git
git clone https://github.com/rewired/signal-cult-patches.git
git clone https://github.com/rewired/signal-cult-patchport.git
git clone https://github.com/rewired/signal-cult-docs.git
python signal-cult-docs/tools/join_sources.py assembled
cd assembled
python assemble.py check
python verify.py
python tools/local_manuals.py --check
```

[Pages prerequisites](tools/PAGES.md) cover browser and media dependencies. For a plugin build inside this snapshot, also run `git submodule update --init --recursive`.

The current docs commit and [sources.json](sources.json) select the four revisions. Use `--heads` to test committed changes in the sibling checkouts before updating the pins. Override paths with `--rack`, `--patches` and `--patchport`. The tool copies local LFS objects, verifies their hashes, checks conflicting paths and records the four revisions in the local commit. The resulting workspace has no publication remote.

## Publication

The [original repository](https://github.com/rewired/signal-cult-rack) retains the full release history, original source paths, issue tracker and published-site branch. All official releases, Pages deployments and library submissions stay there. For a future release, review the assembled changes against the last integrated source snapshot and apply the product updates on a dedicated branch of the release repository. Preserve its README, workflows and release-specific settings. Run the existing [release procedure](https://github.com/rewired/signal-cult-rack/blob/main/tools/RELEASE.md) on the reviewed release commit. Keep the four independent Git histories separate.
