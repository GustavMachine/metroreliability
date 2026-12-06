let
 Source = Csv.Document(File.Contents(ExportFolder & "/fact_episode.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
 Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
 Typed = Table.TransformColumnTypes(Headers,{{"id",type text},{"first_alert_s",type number},{"lead_s",type number},{"coverage_fraction",type number},{"status",type text}},"en-US")
in Typed
