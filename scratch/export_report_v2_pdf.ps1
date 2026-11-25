$wdFormatPDF = 17
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $docxPath = (Resolve-Path "Submission\G24_Project_Report_v2.docx").Path
    $pdfPath = [System.IO.Path]::ChangeExtension($docxPath, ".pdf")
    Write-Output "Opening $docxPath"
    $doc = $word.Documents.Open($docxPath)
    Write-Output "Saving to $pdfPath"
    $doc.SaveAs([ref]$pdfPath, [ref]$wdFormatPDF)
    $doc.Close()
    Write-Output "Successfully exported $pdfPath"
} catch {
    Write-Error $_
    exit 1
} finally {
    $word.Quit()
}
