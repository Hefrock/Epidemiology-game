# Classic (non-flake) dev shell for NixOS / nix-shell.
#
#   nix-shell            # enter a shell with python3 + pygame
#   python3 main.py      # then run the game
#
# Or in one line, without entering the shell:
#   nix-shell --run 'python3 main.py'
#
# pygame here comes from nixpkgs (patched for NixOS), so it finds SDL2 and the
# other native libraries correctly — unlike a pip-installed wheel.
{ pkgs ? import <nixpkgs> { } }:

pkgs.mkShell {
  packages = [
    (pkgs.python3.withPackages (ps: [ ps.pygame ]))
  ];

  shellHook = ''
    echo "Outbreak! dev shell ready — run:  python3 main.py"
  '';
}
