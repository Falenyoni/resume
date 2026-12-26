# Personal portfolio redesign

The site is deliberately static, compatible with the existing S3 and CloudFront hosting.
No Node server is required. No DNS, bucket permissions or payment settings need changing.

## Build and verify

The committed HTML is ready for deployment as-is. To regenerate it after editing the content in `scripts/build_site.py` or the original `blog-posts/` Markdown:

```sh
python3 scripts/build_site.py
python3 scripts/smoke_test.py --static-only
node scripts/test_interactions.cjs
```

The build requires Python 3 and Pandoc. To regenerate the public CV, run
`python3 scripts/build_cv.py` (requires ReportLab and Liberation Sans fonts; set
`CV_FONT_DIR` if the fonts are in a different directory). This updates both the
new and legacy PDF filenames. Static checks require lxml.
For a complete browser test, install Playwright and its Chromium browser, then run
`python3 -m http.server 8791` in the repository root and
`python3 scripts/smoke_test.py` in a second terminal.
The test mocks EmailJS, so it does not send a real message.

## Deploy to the existing hosting

The public files to upload are the ten root HTML pages shown below, the four new
`blog/*.html` pages, the named assets, `sitemap.xml` and `robots.txt`.
Keep existing objects during this rollout, especially the headshot. Both CV filenames point to the updated document so older links remain valid.
Do not sync the entire repository or use `--delete`; source files are not needed on the site.

If using a configured AWS CLI, set BUCKET to the existing website bucket name
(not the domain unless the bucket really has that name).

```bash
# Start from the repository root.
export BUCKET='YOUR_EXISTING_SITE_BUCKET'
aws s3 cp assets/portfolio.css "s3://$BUCKET/assets/portfolio.css" --content-type text/css
aws s3 cp assets/portfolio.js "s3://$BUCKET/assets/portfolio.js" --content-type application/javascript
aws s3 cp assets/contact-new.js "s3://$BUCKET/assets/contact-new.js" --content-type application/javascript
aws s3 cp assets/headshot.jpg "s3://$BUCKET/assets/headshot.jpg"
aws s3 cp assets/Bongani-Nyoni-CV.pdf "s3://$BUCKET/assets/Bongani-Nyoni-CV.pdf" --content-type application/pdf
aws s3 cp 'assets/Bongani -Nyoni-CV.pdf' "s3://$BUCKET/assets/Bongani -Nyoni-CV.pdf" --content-type application/pdf
aws s3 cp blog/ "s3://$BUCKET/blog/" --recursive --exclude '*' --include '*.html' --content-type text/html
for page in about experience expertise work research writing ventures contact privacy; do
  aws s3 cp "$page.html" "s3://$BUCKET/$page.html" --content-type text/html
done
aws s3 cp sitemap.xml "s3://$BUCKET/sitemap.xml" --content-type application/xml
aws s3 cp robots.txt "s3://$BUCKET/robots.txt" --content-type text/plain
aws s3 cp index.html "s3://$BUCKET/index.html" --content-type text/html
```

Use the existing CloudFront distribution's invalidations to refresh the changed
files; check the public homepage, article links, mobile menu, theme and CV download.
Send a test contact message from the live website to verify the existing EmailJS
service and template settings; the form's local challenge is only basic spam friction,
not server-side bot protection. Configure provider-side anti-abuse controls if needed.

The previous legacy hash navigation is redirected by the new site's script.
Old extensionless blog URLs work if the existing hosting serves index.html as their
fallback; otherwise set up redirects at the edge separately.

Rollback by restoring the previous index.html from the previous Git commit and
invalidating that object; the earlier assets remain available.
