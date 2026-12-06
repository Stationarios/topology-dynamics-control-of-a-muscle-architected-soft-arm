# PyElastica Examples

See the [root README](../README.md) for environment setup and the separate computation and plotting scripts. The list below gives case entry points and reference timings on a MacBook Pro M1.

This directory contains scripts for the cases presented in the paper.
Each case has a subdirectory containing its entry point and environment setup.

## Installing Requirements
Install the optional code-formatting tool from the repository root:

```bash
python -m pip install -r optional-requirements.txt
```

## Case Examples

Each case sets its geometry, activation sequence, and output configuration in `set_environment.py` and `run_script.py`.

* [Figure2c](./Figure2c)
    * __Purpose__: Run scripts for Figure 2c in the main text. 
    * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 2 hours.
* [Figure2e](./Figure2e)
    * __Purpose__: Run scripts for Figure 2e in the main text. 
    * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 2 hours.
* [Figure3a](./Figure3a)
    * __Purpose__: Run scripts for Figure 3a in the main text. 
    * [Inject](./Figure3a/Inject)
        * __Purpose__: Run scripts to inject initial bend. First run these scripts then run [Transport](./Figure3a/Transport). 
        * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 1 hour.
    * [Transport](./Figure3a/Transport)
        * __Purpose__: Run scripts for Figure 3a in the main text. 
        * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 1 hour.
* [Figure3b](./Figure3b)
    * __Purpose__: Run scripts for Figure 3b in the main text.
    * [Inject](./Figure3b/Inject)
        * __Purpose__: Run scripts to inject initial bend. First run these scripts then run [Transport](./Figure3b/Transport). 
        * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 1 hour.
    * [Transport](./Figure3b/Transport)
        * __Purpose__: Run scripts for Figure 3b in the main text. 
        * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 1 hour.
* [Figure3c](./Figure3c)
    * __Purpose__: Run scripts for Figure 3c in the main text.
    * [Inject](./Figure3c/Inject)
        * __Purpose__: Run scripts to inject initial bend. First run these scripts then run [Transport](./Figure3c/Transport). 
        * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 1 hour.
    * [Transport](./Figure3c/Transport)
        * __Purpose__: Run scripts for Figure 3b in the main text. 
        * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 1 hour.
* [Figure4a](./Figure4a)
    * __Purpose__: Run scripts for Figure 4a in the main text.
    * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 1 hour 30 minutes.
* [Figure4e](./Figure4e)
    * __Purpose__: Run scripts for Figure 4e in the main text. 
    * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 1 hour 30 minutes.
* [Figure4f](./Figure4f)
    * __Purpose__: Run scripts for Figure 4f in the main text. 
    * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 2 hour and 30 minutes. 
* [Figure4g](./Figure4g)
    * __Purpose__: Run scripts for Figure 4g in the main text. 
    * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 2 hour and 30 minutes. 
* [Figure4i](./Figure4i)
    * __Purpose__: Run scripts for Figure 4i in the main text.
    * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 3 hours. 
* [SquidTentacle](./SquidTentacle)
    * __Purpose__: Run scripts for Squid Tentacle validation in the SI. 
    * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 3 minutes. 
* [SIFigure9](./SIFigure9)
    * __Purpose__: Run scripts for supplementary Figure 9.
    * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 3 hours. 
* [SIFigure10b](./SIFigure10b)
    * __Purpose__: Run scripts for supplementary Figure 10b.
    * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 2 hour 30 minutes.
* [SIFigure11a](./SIFigure11a)
    * __Purpose__: Run scripts for supplementary Figure 11a.
    * __Run Time__: On a Macbook Pro 2021 M1 chip (8 core) 16Gb Ram, simulation takes 1 hour 30 minutes.
