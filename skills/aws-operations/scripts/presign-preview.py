#!/usr/bin/env python3
"""Generate a presigned S3 GET URL and probe its response headers in-process.

Usage (boto3 + requests required; AWS_PROFILE must be set):
  AWS_PROFILE=tte-filemaker python3 presign-preview.py BUCKET KEY [--override] [--expires 900]

Plain mode prints status/content-type/content-disposition for a plain presigned URL
(expect application/octet-stream -> browser downloads).
--override adds response-content-type=application/pdf & response-content-disposition=inline
(expect application/pdf + inline -> browser previews inline).

Why in-process: the terminal tool sandbox masks AKIA... credentials in output, so a
presigned URL captured from CLI stdout into a shell variable is redacted and curl gets 403.
Generate and fetch in one Python process to keep the real signature internal.
"""
import argparse

import boto3
import requests


def probe(label: str, url: str) -> None:
    r = requests.get(url, stream=True, timeout=30)
    print(f"--- {label} ---")
    print("status:", r.status_code)
    print("content-type:", r.headers.get("Content-Type"))
    print("content-disposition:", r.headers.get("Content-Disposition"))
    r.close()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("bucket")
    ap.add_argument("key")
    ap.add_argument("--override", action="store_true",
                    help="add response-content-type=application/pdf & response-content-disposition=inline")
    ap.add_argument("--expires", type=int, default=900)
    ap.add_argument("--region", default="us-east-2")
    args = ap.parse_args()

    s3 = boto3.client("s3", region_name=args.region)
    params = {"Bucket": args.bucket, "Key": args.key}
    if args.override:
        params["ResponseContentType"] = "application/pdf"
        params["ResponseContentDisposition"] = "inline"
    url = s3.generate_presigned_url("get_object", Params=params, ExpiresIn=args.expires)
    probe("OVERRIDE PRESIGN" if args.override else "PLAIN PRESIGN", url)


if __name__ == "__main__":
    main()
