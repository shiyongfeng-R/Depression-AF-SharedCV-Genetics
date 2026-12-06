set -x
curl -sL -o stroke_Mishra2022_GCST90104539.tsv.gz https://ftp.ebi.ac.uk/pub/databases/gwas/summary_statistics/GCST90104001-GCST90105000/GCST90104539/GCST90104539_buildGRCh37.tsv.gz
curl -sL -o ischemicstroke_Mishra2022_GCST90104540.tsv.gz https://ftp.ebi.ac.uk/pub/databases/gwas/summary_statistics/GCST90104001-GCST90105000/GCST90104540/GCST90104540_buildGRCh37.tsv.gz
curl -sL -o pvd_MVP_Verma2024_GCST90475996.tsv.gz https://ftp.ebi.ac.uk/pub/databases/gwas/summary_statistics/GCST90475001-GCST90476000/GCST90475996/GCST90475996.tsv.gz
curl -sL -o hf_Shah2020_GCST009541.gz https://ftp.ebi.ac.uk/pub/databases/gwas/summary_statistics/GCST009001-GCST010000/GCST009541/ShahS_31919418_HeartFailure.gz
for a in GCST90104001-GCST90105000/GCST90104539 GCST90104001-GCST90105000/GCST90104540 GCST90475001-GCST90476000/GCST90475996 GCST009001-GCST010000/GCST009541; do curl -sL https://ftp.ebi.ac.uk/pub/databases/gwas/summary_statistics/$a/md5sum.txt; done > md5_remote.txt
md5sum *.gz > md5_local.txt
echo DONE
