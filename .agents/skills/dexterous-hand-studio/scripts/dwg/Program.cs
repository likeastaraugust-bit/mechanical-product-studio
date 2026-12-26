using System.Globalization;
using System.Text.Json;
using ACadSharp;
using ACadSharp.Entities;
using ACadSharp.IO;
using ACadSharp.Objects;

CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
string stage = "DXF";
void Notify(object sender, NotificationEventArgs e)
{
    string message = $"{stage} {e.NotificationType} {e.Message}";
    if (e.NotificationType == NotificationType.Error)
        throw new InvalidDataException(message, e.Exception);
    Console.Error.WriteLine(message);
}

try
{
    var drawing = DxfReader.Read(args[0], new DxfReaderConfiguration { Failsafe = false }, Notify);
    if (drawing.Header.Version != ACadVersion.AC1032 || (int)drawing.Header.InsUnits != 4)
        throw new InvalidDataException("Expected DXF AC1032 in millimetres.");

    // Reuse the DXF timestamps. ACadSharp otherwise stamps the conversion time.
    drawing.SummaryInfo.CreatedDate = drawing.Header.CreateDateTime;
    drawing.SummaryInfo.ModifiedDate = drawing.Header.UpdateDateTime;

    // ACadSharp 3.8.67 can resolve the default pointer without adding its owner entry.
    var plot = drawing.RootDictionary.GetEntry<CadDictionaryWithDefault>("ACAD_PLOTSTYLENAME");
    if (plot?.DefaultEntry is AcdbPlaceHolder normal && !plot.Any())
        plot.Add("Normal", normal);

    stage = "DWG write";
    DwgWriter.Write(args[1], drawing, notification: Notify);
    stage = "DWG read";
    var reread = DwgReader.Read(args[1], new DwgReaderConfiguration { Failsafe = false }, Notify);
    if (reread.Header.Version != drawing.Header.Version || reread.Header.InsUnits != drawing.Header.InsUnits)
        throw new InvalidDataException("DWG version or drawing units changed.");
    Console.WriteLine(JsonSerializer.Serialize(new
    {
        version = reread.Header.Version.ToString(),
        entity_counts = reread.Entities.GroupBy(e => e.ObjectName).ToDictionary(g => g.Key, g => g.Count()),
        layers = reread.Layers.Select(l => l.Name).Order(),
        dimension_count = reread.Entities.OfType<Dimension>().Count(),
        dimensions_mm = reread.Entities.OfType<Dimension>().Select(d => d.Measurement),
        text_count = reread.Entities.OfType<TextEntity>().Count() + reread.Entities.OfType<MText>().Count()
    }));
    return 0;
}
catch (Exception error)
{
    Console.Error.WriteLine($"{stage} failed. {error}");
    return 1;
}
