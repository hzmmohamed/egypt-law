{
  description = "egypt-law: Egyptian constitutions and laws as a git history (Kedro pipeline)";

  # Same pins as the vref-ism-bibliometrics-poc and d_abm projects, so they share most of the store.
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/b40629efe5d6ec48dd1efba650c797ddbd39ace0";
  inputs.pre-commit-hooks.url = "github:cachix/pre-commit-hooks.nix/033453f85064ccac434dfd957f95d8457901ecd6";

  outputs = {
    self,
    nixpkgs,
    ...
  } @ inputs: let
    supportedSystems = ["x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin"];
    forEachSupportedSystem = f:
      nixpkgs.lib.genAttrs supportedSystems (system:
        f {
          pkgs = import nixpkgs {inherit system;};
          pre-commit-hooks-run = inputs.pre-commit-hooks.lib.${system}.run;
          inherit system;
        });
  in {
    checks = forEachSupportedSystem ({pre-commit-hooks-run, ...}: {
      pre-commit-check = pre-commit-hooks-run {
        src = ./.;
        hooks = {
          black = {
            enable = true;
            files = "\\.py$";
          };
          alejandra.enable = true;
        };
      };
    });

    devShells = forEachSupportedSystem ({
      pkgs,
      system,
      ...
    }: let
      # Not in nixpkgs: built from PyPI with pinned hashes (same as vref-ism-bibliometrics-poc).
      # kedro-telemetry is dropped on purpose: nothing reports usage back to the Kedro project.
      pypiPackages = with pkgs.python313Packages; rec {
        kedro = buildPythonPackage rec {
          pname = "kedro";
          version = "1.9.0";
          pyproject = true;
          build-system = [setuptools];
          src = fetchPypi {
            inherit pname version;
            hash = "sha256-Sr4EKgbsFbtOw3q6+syx+YKjcf9M9UB6RJio/JNzTJw=";
          };
          doCheck = false;
          pythonRemoveDeps = ["kedro-telemetry"];
          pythonRelaxDeps = true;
          dependencies = [
            attrs
            build
            click
            cookiecutter
            dynaconf
            fsspec
            gitpython
            more-itertools
            omegaconf
            parse
            pluggy
            pyyaml
            rich
            tomli-w
            typing-extensions
          ];
        };
        kedro-datasets = buildPythonPackage rec {
          pname = "kedro-datasets";
          version = "10.0.0";
          pyproject = true;
          build-system = [setuptools];
          src = fetchPypi {
            pname = "kedro_datasets";
            inherit version;
            hash = "sha256-uX8PDw8OLC+6jl2Ngnh94+GrXfPjyNJoWpyp2MCdAt4=";
          };
          doCheck = false;
          pythonRelaxDeps = true;
          dependencies = [kedro lazy-loader];
        };
      };

      python = pkgs.python313.withPackages (ps:
        with ps; [
          pymupdf
          pyyaml
          pytest
          pypiPackages.kedro
          pypiPackages.kedro-datasets
        ]);

      # OCR for scanned PDFs with no text layer: Arabic + English models only.
      tesseract = pkgs.tesseract.override {enableLanguages = ["ara" "eng"];};
    in {
      default = pkgs.mkShell {
        shellHook = ''
          ${self.checks.${system}.pre-commit-check.shellHook}
          export KEDRO_DISABLE_TELEMETRY=true
        '';
        packages = [python tesseract pkgs.black pkgs.ruff];
      };
    });
  };
}
