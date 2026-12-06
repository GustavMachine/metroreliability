let
 Source = Csv.Document(File.Contents(ExportFolder & "/fact_alert.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
 Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
 Typed = Table.TransformColumnTypes(Headers,{{"alert_id",Int64.Type},{"segment",Int64.Type},{"date_key",type date},{"time_s",type number},{"onset_s",type number},{"score",type number}},"en-US")
in Typed
