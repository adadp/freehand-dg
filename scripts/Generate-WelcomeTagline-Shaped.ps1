param(
 [Parameter(Mandatory)][string]$FontFile,
 [Parameter(Mandatory)][string]$FontSha256,
 [Parameter(Mandatory)][string]$Family,
 [Parameter(Mandatory)][string]$Line1,
 [Parameter(Mandatory)][string]$Line2,
 [Parameter(Mandatory)][ValidateSet('ar','hi')][string]$Lang,
 [Parameter(Mandatory)][string]$Output
)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName PresentationCore,WindowsBase,PresentationFramework
$path=(Resolve-Path -LiteralPath $FontFile).Path
if((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $FontSha256){throw 'Font hash mismatch'}
$uri=[Uri]::new($path)
$face=[System.Windows.Media.GlyphTypeface]::new($uri)
foreach($line in @($Line1,$Line2)){foreach($c in $line.ToCharArray()){if(-not [char]::IsWhiteSpace($c) -and -not $face.CharacterToGlyphMap.ContainsKey([int]$c)){throw "Missing glyph U+$(([int]$c).ToString('X4'))"}}}
$fontUri=[Uri]::new((Split-Path -Parent $path)+'\')
$fontFamily=[System.Windows.Media.FontFamily]::new($fontUri,"./#$Family")
$type=[System.Windows.Media.Typeface]::new($fontFamily,[System.Windows.FontStyles]::Normal,[System.Windows.FontWeights]::Normal,[System.Windows.FontStretches]::Normal)
$actual=$null
if(-not $type.TryGetGlyphTypeface([ref]$actual)){throw 'No glyph typeface for supplied family'}
if($actual.FontUri.LocalPath -ne $path){throw "Unexpected font selected: $($actual.FontUri.LocalPath)"}
$culture=[Globalization.CultureInfo]::GetCultureInfo($Lang)
$flow=if($Lang -eq 'ar'){[System.Windows.FlowDirection]::RightToLeft}else{[System.Windows.FlowDirection]::LeftToRight}
$geoms=@()
foreach($line in @($Line1,$Line2)){
  $text=[System.Windows.Media.FormattedText]::new($line,$culture,$flow,$type,128,[System.Windows.Media.Brushes]::Black,1.0)
  $geom=$text.BuildGeometry([System.Windows.Point]::new(0,0))
  if($geom.Bounds.Width -le 0 -or $geom.Bounds.Height -le 0){throw 'Empty geometry'}
  $geoms+= $geom
}
$maxW=($geoms | ForEach-Object {$_.Bounds.Width} | Measure-Object -Maximum).Maximum
$maxH=($geoms | ForEach-Object {$_.Bounds.Height} | Measure-Object -Maximum).Maximum
$scale=[Math]::Min(740.0/$maxW,54.0/$maxH)
$inv=[Globalization.CultureInfo]::InvariantCulture
function Num([double]$v){$v.ToString('0.###',$inv)}
$defs=@();$paths=@()
for($i=0;$i -lt 2;$i++){
  $geometry=[System.Windows.Media.PathGeometry]::CreateFromGeometry($geoms[$i])
  $b=$geometry.Bounds; $cx=$b.X+$b.Width/2; $cy=$b.Y+$b.Height/2
  $y=if($i -eq 0){42}else{116}
  $tx=390-$scale*$cx; $ty=$y-$scale*$cy
  $p=$geometry.ToString($inv) -replace '^F[01]\s*',''
  if($p -notmatch '^M'){throw 'Unexpected path format'}
  $gx1=Num(-$tx/$scale);$gx2=Num((780-$tx)/$scale)
  $defs+= '<linearGradient id="sg'+$i+'" gradientUnits="userSpaceOnUse" x1="'+$gx1+'" y1="0" x2="'+$gx2+'" y2="0"><stop offset="0" stop-color="#FF8A2A"/><stop offset=".22" stop-color="#FF4A4A"/><stop offset=".42" stop-color="#FF4D8D"/><stop offset=".58" stop-color="#D43DD0"/><stop offset=".76" stop-color="#7A4DFF"/><stop offset="1" stop-color="#3A78FF"/></linearGradient>'
  $paths+= '<path transform="matrix('+(Num $scale)+' 0 0 '+(Num $scale)+' '+(Num $tx)+' '+(Num $ty)+')" fill="url(#sg'+$i+')" d="'+$p+'"/>'
}
$alt=[Security.SecurityElement]::Escape($Line1+' '+$Line2)
$svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 160" role="img" aria-label="'+$alt+'" lang="'+$Lang+'"><defs>'+($defs -join '')+'</defs><g data-localized-lettering="" fill-rule="nonzero">'+($paths -join '')+'</g></svg>'
[IO.File]::WriteAllText($Output,$svg+[char]10,[Text.UTF8Encoding]::new($false))
[pscustomobject]@{Font=$actual.FontUri.LocalPath;FontSHA256=$FontSha256;Scale=$scale;OutputSHA256=(Get-FileHash -LiteralPath $Output).Hash} | ConvertTo-Json
