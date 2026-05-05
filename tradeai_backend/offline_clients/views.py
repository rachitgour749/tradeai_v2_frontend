from django.shortcuts import render
from rest_framework.views import APIView
from .serializers import OfflineClientSerializers, OfflineHoldingSerializers, SMTPCredentialsSerializer, EmailTemplateSerializer
from .models import OfflineClient, OfflineHolding, SMTPCredentials, EmailTemplate
from rest_framework.response import Response
from rest_framework import status

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from django.http import JsonResponse, HttpResponse
import pandas as pd

from django.http import Http404


from rest_framework.exceptions import ValidationError
from rest_framework.parsers import MultiPartParser, FormParser
from django.core.mail import get_connection, EmailMessage

from django.template.loader import render_to_string
from django.utils.html import strip_tags

import datetime
from django.template.loader import get_template


class clientsUploade(APIView):
    @method_decorator(csrf_exempt)
    def post(self, request):
        try:
            file = request.FILES['file']
            user_id = request.data.get('user_id')
            if not file:
                return Response({"Message": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)
            
            df = pd.read_excel(file)

            for _, row in df.iterrows():
                client_code = str(row['ClientId']).strip()
                user = str(user_id).strip()
                if not OfflineClient.objects.filter(clientCode=client_code, user=user).exists():
                    OfflineClient.objects.create(
                        clientCode=client_code,
                        clientName=row['ClientName'].strip(),
                        brokerName=row['BrokerName'].strip(),
                        email=row['email'].strip() if pd.notnull(row['email']) else None,
                        user=user
                    )
            return Response({"Message": "Clients saved successfully"}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"Message": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class singleClientsUploade(APIView):
    @method_decorator(csrf_exempt)
    def post(self, request):
        try:
            serializer_data = OfflineClientSerializers(data=request.data)
            if serializer_data.is_valid():
                serializer_data.save()
                return Response({"Message": "Client saved successfully"}, status=status.HTTP_200_OK)
            return Response(serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"Message": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
class getAlltheClientsForUser(APIView):
    @method_decorator(csrf_exempt)
    def get(self, request, user_id):
        try:
            clients = OfflineClient.objects.filter(user=user_id)
            client_data = [{'id':client.id,
                            'clientCode': client.clientCode,
                            'clientName': client.clientName,
                            'brokerName': client.brokerName,
                            'email': client.email,
                            'user': client.user} for client in clients]
            return Response({"clients": client_data}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"Message": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
    @method_decorator(csrf_exempt)
    def delete(self, request, user_id):
        try:
            clients = OfflineClient.objects.filter(user=user_id)
            clients.delete()
            return Response({"message": "All clients deleted successfully"}, status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            return Response({"Message": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
class getAllClientsExtraForUser(APIView):
    @method_decorator(csrf_exempt)
    def get(self, request, user_id):
        try:
            clients = OfflineClient.objects.filter(user=user_id)
            client_data = [{'id':client.id,
                            'name': client.clientCode,
                            'clientName': client.clientName,
                            'broker': client.brokerName,
                            'email': client.email,
                            'user': client.user,
                            'is_offline' : True} for client in clients]
            return Response({"clients": client_data}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"Message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class OfflineBrokersHealthView(APIView):
    def get(self, request, user_id):
        unique_brokers = OfflineClient.objects.filter(user=user_id).values_list('brokerName', flat=True).distinct()
        data = [{broker: None} for broker in unique_brokers]

        response = {
            "message": "Offline Health Status",
            "data": data,
            "error": False,
            "status": "success",
            "method": "POST"
        }
        return JsonResponse(response, safe=False)
    
class singleClientsDetailsApi(APIView):
    def get_object(self, id):
        try:
            client_obj = OfflineClient.objects.get(id=id)
            return client_obj
        except:
            raise Http404
        
    @method_decorator(csrf_exempt)
    def get(self, request, id):
        client_obj = self.get_object(id)
        client_serializers = OfflineClientSerializers(client_obj)
        print(client_serializers.data)
        return Response({'data':client_serializers.data}, status=status.HTTP_200_OK)
    
    @method_decorator(csrf_exempt)
    def put(self, request, id):
        client_obj = self.get_object(id)
        client_serializers = OfflineClientSerializers(client_obj, data=request.data)
        if client_serializers.is_valid():
            client_serializers.save()
            return Response({'Message' : "Client updated successfully"}, status=status.HTTP_200_OK)
        return Response(client_serializers.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @method_decorator(csrf_exempt)
    def delete(self, request, id):
        client_obj = self.get_object(id)
        client_obj.delete()
        return Response({"Message": "Client deleted successfully"}, status=status.HTTP_200_OK)
    


class SingleHoldingCreate(APIView):
    @method_decorator(csrf_exempt)
    def post(self, request):
        serializer = OfflineHoldingSerializers(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"Message": "Holding saved successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class SingleHoldingDetailsApi(APIView):
    def get_object(self, id):
        try:
            holding_obj = OfflineHolding.objects.get(id=id)
            return holding_obj
        except:
            raise Http404
    
    @method_decorator(csrf_exempt)
    def get(self, request, id):
        holding_obj = self.get_object(id)
        holding_serializers = OfflineHoldingSerializers(holding_obj)
        print(holding_serializers.data)
        return Response({'data':holding_serializers.data}, status=status.HTTP_200_OK)
    
    @method_decorator(csrf_exempt)
    def put(self, request, id):
        holding_obj = self.get_object(id)
        holding_serializers = OfflineHoldingSerializers(holding_obj, data=request.data)
        if holding_serializers.is_valid():
            holding_serializers.save()
            return Response({'Message' : "Holding updated successfully"}, status=status.HTTP_200_OK)
        return Response(holding_serializers.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @method_decorator(csrf_exempt)
    def delete(self, request, id):
        holding_obj = self.get_object(id)
        holding_obj.delete()
        return Response({"Message": "Holding deleted successfully"}, status=status.HTTP_200_OK)



class holdingssUploade(APIView):
    parser_classes = (MultiPartParser, FormParser)

    @method_decorator(csrf_exempt)
    def post(self, request):
        file_obj = request.FILES.get('file')
        if not file_obj or not file_obj.name.endswith('.xlsx'):
            return Response({"error": "File format not supported. Please upload an Excel file."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            df = pd.read_excel(file_obj)
        except Exception as e:
            return Response({"error": "Failed to read Excel file. Error: " + str(e)}, status=status.HTTP_400_BAD_REQUEST)

        success_records = []
        failed_records = []

        records = []
        for index, row in df.iterrows():
            data = {
                'client_id': row['ClientId'],
                'client_name': row['ClientName'],
                'broker_name': row['BrokerName'],
                'symbol': row['Symbol'],
                'buy_price': row['BuyPrice'],
                'quantity': row['Quantity'],
                'exchange': row.get('Exchange', 'BSE')
            }
            serializer = OfflineHoldingSerializers(data=data)
            if serializer.is_valid():
                try:
                    instance = serializer.save()
                    records.append(instance)
                    success_records.append(data)
                except ValidationError as e:
                    failed_records.append({"index": index, "data": data, "errors": e.detail})
            else:
                failed_records.append({"index": index, "data": data, "errors": serializer.errors})

        return Response({
            "success_records": success_records,
            "failed_records": failed_records
        }, status=status.HTTP_200_OK)

class SMTPCredentialsView(APIView):
    def get(self, request):
        credentials = SMTPCredentials.get_instance()
        if credentials:
            serializer = SMTPCredentialsSerializer(credentials)
            return Response({"data" : serializer.data, "status" :"success"}, status=status.HTTP_200_OK)
        return Response({"error": "SMTP credentials not found.", "status" :"error"}, status=status.HTTP_404_NOT_FOUND)
    
    def default_html(self):
        try:
            email_template = EmailTemplate(
                subject="Place Order Confirmation Email",
                content=""" <html> <head> <style> body {font-family: Arial, sans-serif;line-height: 1.6;margin: 20px;}.container {max-width: 600px;margin: auto;padding: 20px;border: 1px solid #ccc;border-radius: 10px;}.header {font-size: 1.2em;margin-bottom: 20px;}.content {margin-bottom: 20px;}table {width: 100%;border-collapse: collapse;margin-bottom: 20px;}table, th, td {border: 1px solid #ccc;}th, td {padding: 10px;text-align: left;}.signature {margin-top: 20px;} </style> </head><body><div class='container'><div class='header'>Dear {{receiver_name}},</div><div class='content'>Kindly confirm that the following orders can be placed in your {{broker}} trading account (Client ID: {{client_id}}) on {{date}}.</div> <div class='content'><table><thead><tr><th>Symbol</th> <th>Quantity</th><th>Order Side</th><th>Order Type</th><th>Exchange</th>{% if orders|length > 0 and orders.0.LimitPrice > 0 %}<th>Limit Price</th>{% endif %}{% if orders|length > 0 and orders.0.SLTriggerPrice > 0 %}<th>Trigger Price</th>{% endif %}</tr></thead><tbody>{% for order in orders %}<tr><td>{{ order.Symbol }}</td><td>{{ order.Quantity }}</td><td>{{ order.OrderSide }}</td><td>{{ order.OrderType }}</td><td>{{ order.Exchange }}</td>{% if order.LimitPrice > 0 %}<td>{{ order.LimitPrice }}</td>{% endif %}{% if order.SLTriggerPrice > 0 %}<td>{{ order.SLTriggerPrice }}</td>{% endif %}</tr>{% endfor %}</tbody></table></div><div class='signature'>Thanks and Regards,<br>MoneyCompound Solutions<br></div></body></html>""")
            email_template.save()
            return True
        except Exception as e:
            return str(e)


    def post(self, request):
        credentials = SMTPCredentials.get_instance()
        if credentials:
            serializer = SMTPCredentialsSerializer(credentials, data=request.data, partial=True)
            try:
                template = EmailTemplate.objects.first()
                if template is None:
                    self.default_html()
            except:
                pass
        else:
            try:
                template = EmailTemplate.objects.first()
                if template is None:
                    self.default_html()
            except:
                pass
            serializer = SMTPCredentialsSerializer(data=request.data)
        
        if serializer.is_valid():
            try:
                serializer.save()
                return Response({"message": "SMTP credentials updated successfully.", "status" :"success"}, status=status.HTTP_200_OK)
            except ValueError as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
            except Exception as e:
                return Response({"error": "An error occurred while updating SMTP credentials.", "status" :"error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class EmailTemplateView(APIView):
    def get(self, request):
        try:
            template = EmailTemplate.objects.get()
            serializer = EmailTemplateSerializer(template)
            return Response({"data" : serializer.data, "status" :"success"}, status=status.HTTP_200_OK)
        except EmailTemplate.DoesNotExist:
            return Response({"error": "Email template not found.", "status" :"error"}, status=status.HTTP_404_NOT_FOUND)

    def post(self, request):
        try:
            template = EmailTemplate.objects.get()
            serializer = EmailTemplateSerializer(template, data=request.data, partial=True)
        except EmailTemplate.DoesNotExist:
            serializer = EmailTemplateSerializer(data=request.data)
        
        if serializer.is_valid():
            try:
                serializer.save()
                return Response({"message": "Email template saved successfully.", "status" :"success"}, status=status.HTTP_200_OK)
            except ValueError as e:
                return Response({"error": str(e), "status" :"error"}, status=status.HTTP_400_BAD_REQUEST)
            except Exception as e:
                return Response({"error": "An error occurred while saving the email template.", "status" :"error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class SendMail(APIView):
    @staticmethod
    def send_email(receiver_email,
                   receiver_name,
                   broker,
                   client_id,
                   order_details):
        try:
            current_date = datetime.datetime.now()
            formatted_date = current_date.strftime("%B %d, %Y")
            context = {"receiver_name": receiver_name,
                       "broker": broker,
                       "date": formatted_date,
                       "client_id": client_id,
                       "orders": order_details
                       }
            try:
                email_template = EmailTemplate.objects.first()
            except Exception as e:
                email_template = None
            
            if email_template:
                convert_to_html_content = email_template.render_content(context)
                subject = email_template.subject if email_template.subject else 'Place Order Confirmation Email'
            else:
                template = get_template('email_template.html')
                convert_to_html_content = template.render(context)
                subject = 'Place Order Confirmation Email'
                
            plain_message = strip_tags(convert_to_html_content)
            smtp_credentials = SMTPCredentials.get_instance()
            if not smtp_credentials:
                raise Exception("SMTP credentials not found")

            connection = get_connection(
                host=smtp_credentials.smtp_host,
                port=smtp_credentials.smtp_port,
                username=smtp_credentials.smtp_username,
                password=smtp_credentials.smtp_password,
                use_tls=smtp_credentials.use_tls,
                use_ssl=smtp_credentials.use_ssl
            )

            email = EmailMessage(
                subject=subject,
                body=convert_to_html_content,
                from_email=smtp_credentials.smtp_username,
                to=[receiver_email],
                connection=connection
            )
            email.content_subtype = "html"
            email.send(fail_silently=False)
            print("Email sent successfully")
            return True
        except Exception as e:
            print(f"Email sending failed: {str(e)}")
            return False

    def post(self, request):
        data = request.data
        receiver_email = data.get("receiver_email")
        receiver_name = data.get("receiver_name")
        broker = data.get("broker")
        client_id = data.get("client_id")
        order_details = data.get("order_details")

        if not all([receiver_email, receiver_name, broker, client_id, order_details]):
            return Response({"error": "Missing required fields"}, status=status.HTTP_400_BAD_REQUEST)

        if self.send_email(receiver_email, receiver_name, broker, client_id, order_details):
            return Response({"Message": "Email sent successfully"}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Failed to send email'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)