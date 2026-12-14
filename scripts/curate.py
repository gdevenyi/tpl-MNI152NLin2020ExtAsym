#!/usr/bin/env python3
"""Reproducible curation script for tpl-MNI152NLin2020ExtAsym (TemplateFlow 2.0.0).

Packages the ICBM 152 Extended Nonlinear Asymmetrical template (2020) with +55 mm
inferior head-and-neck coverage from the official NIST archive into RAS+
compressed NIfTI (.nii.gz) with consistent sform/qform (MNI_152) and full
TemplateFlow 2.0.0 metadata.
"""

from __future__ import annotations

import argparse
import json
import shutil
import ssl
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import nibabel as nib
import numpy as np

ASYM_ZIP_URL = (
    "https://www.bic.mni.mcgill.ca/~vfonov/icbm/2020/"
    "icbm152_ext55_model_asym_2020_nifti.zip"
)

README_TEXT = """# ICBM 152 Extended Nonlinear Asymmetrical Template (2020)

Unbiased natural (asymmetric) nonlinear average of 152 healthy adult MRI scans
from the International Consortium for Brain Mapping (ICBM) with 55 mm of
extended inferior Z coverage to capture the lower head and upper neck.

## Population

Constructed from the standard ICBM 152 young adult cohort (86 males, 66 females;
mean age 25.02 ± 4.90 years, range 18–44 years, IQR 21–28 years; handedness
8.57 ± 2.50 on a 0–10 scale for 141 participants; 129 Caucasian, 15 Asian, 1
mixed descent).

## Construction Methods

Following the unbiased iterative nonlinear template construction procedure of
Fonov et al. (2009, 2011), all 152 subjects' T1w, T2w, and PDw scans were
aligned without applying a brain mask during nonlinear registration and on an
inferiorly extended field of view (1 mm isotropic, 193 × 239 × 263 voxels,
origin [-96, -132, -148] mm). Mask-free nonlinear registration produces a sharp
average of extracranial head and neck tissues for surgical and intervention
planning. Because mask-free registration differs slightly in brain shape from
the masked 2009c release, this template defines a distinct stereotaxic space.

## Included Files

- `tpl-MNI152NLin2020ExtAsym_res-1_{T1w,T2w,PDw}.nii.gz`: unbiased average
  anatomical templates.
- `tpl-MNI152NLin2020ExtAsym_res-1_desc-brain_mask.nii.gz`: binary brain mask
  (`uint8`, from `mni_icbm152_t1_tal_nlin_asym_55_ext_mask.nii`).
- `tpl-MNI152NLin2020ExtAsym_res-1_label-brain_probseg.nii.gz`: probabilistic
  brain mask clamped to `[0, 1]` (from `mni_icbm152_mask_tal_nlin_asym_55_ext.nii`).

## License

Distributed under the permissive MNI/McGill license (`LicenseRef-HPND-MNI`; see
`LICENSE`).

## References

- Fonov VS, Evans AC, Botteron K, Almli CR, McKinstry RC, Collins DL, BDCG
  (2011). Unbiased average age-appropriate atlases for pediatric studies.
  *NeuroImage* 54(1):313–327. https://doi.org/10.1016/j.neuroimage.2010.07.033
- Fonov VS, Evans AC, McKinstry RC, Almli CR, Collins DL (2009). Unbiased
  nonlinear average age-appropriate brain templates from birth to adulthood.
  *NeuroImage* 47(Suppl 1):S102. https://doi.org/10.1016/S1053-8119(09)70884-5
- Collins DL, Zijdenbos AP, Baaré WFC, Evans AC (1999). ANIMAL+INSECT: Improved
  Cortical Structure Segmentation. *IPMI LNCS* 1613:210–223.
  https://doi.org/10.1007/3-540-48714-X_16
"""

CHANGES_TEXT = """2.0.0 2026-12-14
  - Initial TemplateFlow 2.0.0 curation of ICBM 152 Extended Nonlinear Asymmetrical template (2020).
  - Included T1w, T2w, PDw, binary brain mask, and probabilistic brain mask on the 1 mm extended grid.
"""


def download_if_missing(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=180) as resp, open(
            dest, "wb"
        ) as out:
            shutil.copyfileobj(resp, out)
    return dest


def load_ras(path: Path) -> tuple[np.ndarray, np.ndarray]:
    img = nib.as_closest_canonical(nib.load(path))
    return np.asanyarray(img.dataobj), img.affine.astype(np.float64)


def write_nifti(
    arr: np.ndarray,
    affine: np.ndarray,
    dtype,
    dst: Path,
    scaled_int16: bool = False,
) -> dict:
    if scaled_int16:
        out = nib.Nifti1Image(arr.astype(np.float32), affine)
        out.set_data_dtype(np.int16)
        out.header.set_slope_inter(np.nan, np.nan)
    else:
        out = nib.Nifti1Image(arr.astype(dtype), affine)
        out.set_data_dtype(dtype)
        out.header.set_slope_inter(None, None)
    out.set_sform(affine, code=4)
    out.set_qform(affine, code=4)
    out.header.set_xyzt_units("mm")
    dst.parent.mkdir(parents=True, exist_ok=True)
    nib.save(out, dst)
    return {
        "zooms": [round(float(z), 6) for z in out.header.get_zooms()[:3]],
        "shape": [int(s) for s in out.shape[:3]],
        "origin": [round(float(x), 6) for x in affine[:3, 3]],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Target tpl-MNI152NLin2020ExtAsym directory.",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=Path.cwd() / ".cache",
        help="Directory to cache upstream downloads.",
    )
    args = parser.parse_args()

    out_dir = args.output_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    asym_zip = download_if_missing(
        ASYM_ZIP_URL, args.cache_dir / "icbm152_ext55_model_asym_2020_nifti.zip"
    )

    with tempfile.TemporaryDirectory(dir=args.cache_dir) as tmp:
        tmp_path = Path(tmp)
        with zipfile.ZipFile(asym_zip) as zf:
            zf.extractall(tmp_path / "asym")

        src = tmp_path / "asym" / "icbm152_ext55_model_asym_2020"
        copying = (src / "COPYING").read_text(encoding="utf-8").strip()
        (out_dir / "LICENSE").write_text(
            f"SPDX-License-Identifier: LicenseRef-HPND-MNI\n\n{copying}\n",
            encoding="utf-8",
        )

        t1_data, ref_aff = load_ras(src / "mni_icbm152_t1_tal_nlin_asym_55_ext.nii")
        grid = write_nifti(
            t1_data,
            ref_aff,
            np.int16,
            out_dir / "tpl-MNI152NLin2020ExtAsym_res-1_T1w.nii.gz",
            scaled_int16=True,
        )
        t2_data, aff = load_ras(src / "mni_icbm152_t2_tal_nlin_asym_55_ext.nii")
        write_nifti(
            t2_data,
            aff,
            np.int16,
            out_dir / "tpl-MNI152NLin2020ExtAsym_res-1_T2w.nii.gz",
            scaled_int16=True,
        )
        pd_data, aff = load_ras(src / "mni_icbm152_pd_tal_nlin_asym_55_ext.nii")
        write_nifti(
            pd_data,
            aff,
            np.int16,
            out_dir / "tpl-MNI152NLin2020ExtAsym_res-1_PDw.nii.gz",
            scaled_int16=True,
        )

        bmask, aff = load_ras(src / "mni_icbm152_t1_tal_nlin_asym_55_ext_mask.nii")
        write_nifti(
            (np.rint(bmask) > 0).astype(np.uint8),
            aff,
            np.uint8,
            out_dir / "tpl-MNI152NLin2020ExtAsym_res-1_desc-brain_mask.nii.gz",
        )

        pmask, aff = load_ras(src / "mni_icbm152_mask_tal_nlin_asym_55_ext.nii")
        write_nifti(
            np.clip(pmask, 0.0, 1.0),
            aff,
            np.float32,
            out_dir / "tpl-MNI152NLin2020ExtAsym_res-1_label-brain_probseg.nii.gz",
        )

    desc = {
        "Authors": [
            "Fonov V",
            "Evans AC",
            "Botteron K",
            "Almli CR",
            "McKinstry RC",
            "Collins DL",
        ],
        "BIDSVersion": "1.11.0",
        "Curators": ["Devenyi GA"],
        "Description": (
            "Unbiased mask-free nonlinear asymmetric average of 152 healthy adult ICBM "
            "MRI scans with 55 mm extended inferior head-and-neck coverage."
        ),
        "Identifier": "MNI152NLin2020ExtAsym",
        "License": "LicenseRef-HPND-MNI",
        "Name": "ICBM 152 Extended Nonlinear Asymmetrical template (2020)",
        "ReferencesAndLinks": [
            "https://doi.org/10.1016/j.neuroimage.2010.07.033",
            "https://doi.org/10.1016/S1053-8119(09)70884-5",
            "https://doi.org/10.1007/3-540-48714-X_16",
            "https://nist.mni.mcgill.ca/icbm-152-extended-nonlinear-atlases-2020/",
        ],
        "Species": "Homo sapiens",
        "TemplateFlowVersion": "2.0.0",
        "Version": "2020",
        "res": {"1": grid},
    }
    (out_dir / "template_description.json").write_text(
        json.dumps(desc, indent=2) + "\n", encoding="utf-8"
    )
    (out_dir / "README.md").write_text(README_TEXT, encoding="utf-8")
    (out_dir / "CHANGES").write_text(CHANGES_TEXT, encoding="utf-8")
    print(f"Curated tpl-MNI152NLin2020ExtAsym into {out_dir}")


if __name__ == "__main__":
    main()
