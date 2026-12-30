# Generate two-line outlined artwork from an explicitly supplied, local font.
# No font installation, web access or dependencies beyond Windows .NET.
param(
  [Parameter(Mandatory)][string]$FontFile,
  [Parameter(Mandatory)][string]$FontSha256,
  [Parameter(Mandatory)][string]$Line1,
  [Parameter(Mandatory)][string]$Line2,
  [Parameter(Mandatory)][ValidateSet('fr','de','it','ja','ru','es','zh-CN','en','ko','pt','pt-BR','pl','nl','zh-TW','id','tr','uk','vi')][string]$Lang,
  [Parameter(Mandatory)][string]$Output
)
$ErrorActionPreference='Stop'
if((Get-FileHash -LiteralPath $FontFile -Algorithm SHA256).Hash.ToLowerInvariant() -ne $FontSha256.ToLowerInvariant()){throw 'Font checksum mismatch'}
Add-Type -AssemblyName System.Drawing.Common
$fonts=[Drawing.Text.PrivateFontCollection]::new()
$paths=@()
try {
  $fonts.AddFontFile((Resolve-Path -LiteralPath $FontFile).Path)
  if($fonts.Families.Count -ne 1){throw 'Expected a single font family'}
  $family=$fonts.Families[0]
  if(-not $family.IsStyleAvailable([Drawing.FontStyle]::Regular)){throw 'Regular style unavailable'}
  $fmt=[Drawing.StringFormat]::GenericTypographic
  foreach($line in @($Line1,$Line2)){
    if(-not $line.Trim()){throw 'Empty lettering'}
    $g=[Drawing.Drawing2D.GraphicsPath]::new([Drawing.Drawing2D.FillMode]::Winding)
    $g.AddString($line,$family,[int][Drawing.FontStyle]::Regular,128,[Drawing.PointF]::new(0,0),$fmt)
    if($g.PointCount -lt 10){throw 'No visible outlines'}
    $paths+= $g
  }
  $bounds=@($paths | ForEach-Object {$_.GetBounds()})
  $maxWidth=($bounds | Measure-Object Width -Maximum).Maximum
  $maxHeight=($bounds | Measure-Object Height -Maximum).Maximum
  $scale=[Math]::Min(740.0/$maxWidth,54.0/$maxHeight)
  if(-not ($scale -gt 0)){throw 'Invalid outline dimensions'}
  $invariant=[Globalization.CultureInfo]::InvariantCulture
  function Coord($p,$b,$scale,$cy){
    $x=390.0+($p.X-($b.X+$b.Width/2.0))*$scale
    $y=$cy+($p.Y-($b.Y+$b.Height/2.0))*$scale
    return "$($x.ToString('0.###',$invariant)) $($y.ToString('0.###',$invariant))"
  }
  $result=@()
  for($idx=0;$idx -lt 2;$idx++){
    $points=$paths[$idx].PathPoints;$types=$paths[$idx].PathTypes;$b=$bounds[$idx];$cy=if($idx -eq 0){42.0}else{116.0}
    $out=[Collections.Generic.List[string]]::new()
    for($i=0;$i -lt $points.Length;){
      $kind=$types[$i] -band 7
      if($kind -eq 0){$out.Add('M'+(Coord $points[$i] $b $scale $cy));$last=$i;$i++}
      elseif($kind -eq 1){$out.Add('L'+(Coord $points[$i] $b $scale $cy));$last=$i;$i++}
      elseif($kind -eq 3){
        if($i+2 -ge $points.Length -or ($types[$i+1] -band 7) -ne 3 -or ($types[$i+2] -band 7) -ne 3){throw 'Incomplete cubic segment'}
        $out.Add('C'+(Coord $points[$i] $b $scale $cy)+' '+(Coord $points[$i+1] $b $scale $cy)+' '+(Coord $points[$i+2] $b $scale $cy));$last=$i+2;$i+=3
      } else {throw "Unknown path type $kind"}
      if(($types[$last] -band 128) -ne 0){$out.Add('Z')}
    }
    $result+= '<path d="'+($out -join ' ')+'"/>'
  }
  $alt=[Security.SecurityElement]::Escape($Line1+' '+$Line2)
  $svg=@"
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 160" role="img" aria-label="$alt" lang="$Lang">
  <defs><linearGradient id="sg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="780" y2="0">
    <stop offset="0" stop-color="#FF8A2A"/><stop offset=".22" stop-color="#FF4A4A"/>
    <stop offset=".42" stop-color="#FF4D8D"/><stop offset=".58" stop-color="#D43DD0"/>
    <stop offset=".76" stop-color="#7A4DFF"/><stop offset="1" stop-color="#3A78FF"/>
  </linearGradient></defs>
  <g data-localized-lettering="" fill="url(#sg)" fill-rule="nonzero">
    $($result[0])
    $($result[1])
  </g>
</svg>
"@
  [IO.File]::WriteAllText($Output,$svg.Replace([string][char]13,[string]::Empty)+[char]10,[Text.UTF8Encoding]::new($false))
  [pscustomobject]@{Family=$family.Name;FontSha256=$FontSha256;LineWidths=@($bounds|ForEach-Object {$_.Width*$scale});LineHeights=@($bounds|ForEach-Object {$_.Height*$scale});OutputSha256=(Get-FileHash -LiteralPath $Output -Algorithm SHA256).Hash.ToLowerInvariant()} | ConvertTo-Json -Depth 4
} finally {foreach($g in $paths){$g.Dispose()};$fonts.Dispose()}
