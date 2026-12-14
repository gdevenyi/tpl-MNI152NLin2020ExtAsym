# ICBM 152 Extended Nonlinear Asymmetrical Template (2020)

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
