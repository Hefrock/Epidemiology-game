{
  description = "Outbreak! — The Epidemiology Detective (a pygame game)";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = f:
        nixpkgs.lib.genAttrs systems (system: f (import nixpkgs { inherit system; }));
    in
    {
      # `nix develop`  -> shell with python3 + pygame, then `python3 main.py`
      devShells = forAllSystems (pkgs: {
        default = pkgs.mkShell {
          packages = [ (pkgs.python3.withPackages (ps: [ ps.pygame ])) ];
          shellHook = ''
            echo "Outbreak! dev shell ready — run:  python3 main.py"
          '';
        };
      });

      # `nix run`  -> launches the game directly
      apps = forAllSystems (pkgs: {
        default = {
          type = "app";
          program = toString (pkgs.writeShellScript "outbreak" ''
            exec ${pkgs.python3.withPackages (ps: [ ps.pygame ])}/bin/python3 \
              ${self}/main.py
          '');
        };
      });
    };
}
