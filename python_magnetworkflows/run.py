"""Parametric study automation for magnet cooling simulations.

This script automates running multiple combinations of cooling methods,
heat transfer correlations, and friction models for magnetworkflow simulations.
It generates a shell script with all parameter combinations and executes them
using MPI parallelization.
"""

import argparse
import configparser
import os
import subprocess
import sys


def main():
    """Main entry point for parametric simulation runner.

    This function:
    1. Parses command-line arguments for simulation parameters
    2. Reads the Feel++ configuration file to extract directory and mesh settings
    3. Generates a shell script that runs all combinations of:
       - Cooling methods (mean, meanH, grad, gradH, gradHZ, gradHZH)
       - Heat transfer correlations (Montgomery, Dittus, Colburn, Silverberg)
       - Friction models (Constant, Blasius, Filonenko, Colebrook, Swamee)
    4. Updates configuration files for each run (mesh partitioning, output directories)
    5. Constructs MPI commands with proper arguments
    6. Executes the generated shell script
    7. Cleans up temporary files

    Returns:
        int: Exit code (0 for success)

    Note:
        - Heat correlations and friction models are only varied for cooling methods
          containing 'H' (gradH, gradHZ, gradHZH, meanH)
        - For other cooling methods, only Montgomery heat correlation and Constant
          friction are used
        - The script uses perl to modify configuration files in-place
    """
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "type",
        help="choose cli or commissioning",
        type=str,
        choices=["cli", "commissioning"],
    )
    parser.add_argument(
        "--cfgfile",
        help="input cfg file",
        type=str,
    )
    parser.add_argument(
        "--mdata",
        help="mdata for cli",
        type=str,
    )
    parser.add_argument("--np", help="number of cores", type=int, default=1)
    parser.add_argument(
        "--coolings",
        help="what coolings do you want",
        nargs="+",
        metavar="coolings",
        type=str,
        choices=["mean", "meanH", "grad", "gradH", "gradHZ", "gradHZH"],
        default=["mean", "meanH", "grad", "gradH"],
    )
    parser.add_argument(
        "--hcorrelations",
        help="what heat correlations do you want",
        nargs="+",
        metavar="hcorrelations",
        type=str,
        choices=["Montgomery", "Dittus", "Colburn", "Silverberg"],
        default=["Montgomery"],
    )
    parser.add_argument(
        "--frictions",
        help="what frictions do you want",
        nargs="+",
        metavar="frictions",
        type=str,
        choices=["Constant", "Blasius", "Filonenko", "Colebrook", "Swamee"],
        default=["Constant"],
    )
    parser.add_argument(
        "--itermax",
        help="specify maximum iteration (default: 10)",
        type=int,
        default=100,
    )
    parser.add_argument(
        "--eps",
        help="requested tolerance, forwarded to the workflow (default: workflow default, 1.e-3)",
        type=float,
    )
    parser.add_argument(
        "--heatTol",
        help="heat tolerance, forwarded to the workflow (default: workflow default, 1.e-2)",
        type=float,
    )
    parser.add_argument("--debug", help="activate debug", action="store_true")
    args = parser.parse_args()
    args.cfgfile = os.path.abspath(args.cfgfile)

    feelpp_config = configparser.ConfigParser()
    basedir = None
    with open(args.cfgfile) as inputcfg:
        feelpp_config.read_string("[DEFAULT]\n[main]\n" + inputcfg.read())
        feelpp_directory = feelpp_config["main"]["directory"]
        feelpp_directory = feelpp_directory.split("/")
        basedir = os.path.dirname(args.cfgfile)
        cfgfile = args.cfgfile.replace(basedir + "/", "")
        basedir = basedir.replace("/" + basedir.split("/")[-1], "")
        meshmodel = feelpp_config["cfpdes"]["mesh.filename"]
        if meshmodel.endswith(".msh"):
            meshmodel = meshmodel.replace(".msh", "")
        elif meshmodel.endswith(".json"):
            meshmodel = meshmodel.split("_p")[0]
        if args.debug:
            print("feelpp_directory=", feelpp_directory)
            print("basedir=", basedir)
            print("cfgfile=", cfgfile)
            print("meshmodel=", meshmodel)

    with open(f"{basedir}/run_{args.type}.sh", "w") as f:
        for cooling in args.coolings:
            f.write(f"# Cooling={cooling}\n")
            f.write(
                f"perl -pi -e 's|mesh.filename=.*|mesh.filename={meshmodel}_p{args.np}.json|' {basedir}/{cooling}/{cfgfile};\n\n"
            )

            heatcorrelations = ["Montgomery"]
            frictions = ["Constant"]
            if "H" in cooling:
                heatcorrelations = args.hcorrelations
                frictions = args.frictions

            for heatcorrelation in heatcorrelations:
                f.write(f"## Heat Correlation={heatcorrelation}\n")

                for friction in frictions:
                    f.write(f"### Friction={friction}\n")
                    f.write(
                        f"perl -pi -e 's|directory=.*|directory={feelpp_directory[0]}/{feelpp_directory[1]}/{cooling}/{heatcorrelation}/{friction}|' {basedir}/{cooling}/{cfgfile};\n"
                    )
                    cool = cooling
                    if cool == "gradHZH":
                        cool = "gradHZ"
                    commandline = f"mpiexec -n {args.np} -bind-to core python -m python_magnetworkflows.{args.type} --mdata '{args.mdata}' {basedir}/{cooling}/{cfgfile} --reloadcfg --cooling {cool} --heatcorrelation {heatcorrelation} --friction {friction} --itermax {args.itermax}"
                    if args.eps is not None:
                        commandline += f" --eps {args.eps}"
                    if args.heatTol is not None:
                        commandline += f" --heatTol {args.heatTol}"
                    if args.debug:
                        commandline = commandline + " --debug "
                    f.write(
                        f"{commandline} > {basedir}/{cooling}/{args.type}_{cooling}_{heatcorrelation}_{friction}.log 2>&1;\n\n"
                    )

    subprocess.run(["sh", f"{basedir}/run_{args.type}.sh"], check=True)
    os.remove(f"{basedir}/run_{args.type}.sh")

    return 0


if __name__ == "__main__":
    sys.exit(main())
