let
 Source = Csv.Document(File.Contents(ExportFolder & "/fact_hour.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
 Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
 Typed = Table.TransformColumnTypes(Headers,{{"hour_key",type text},{"date_key",type date},{"samples",Int64.Type},{"observed_intervals",Int64.Type},{"observed_seconds",type number},{"pressure_sum",type number},{"pressure_min",type number},{"current_sum",type number},{"oil_sum",type number}},"en-US")
in Typed
